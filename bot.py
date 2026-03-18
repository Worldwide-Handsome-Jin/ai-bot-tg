"""
Telegram AI Bot — powered by OpenAI GPT
Supports multi-turn conversations with per-user session memory.
"""

import logging
import os
from collections import defaultdict
from dotenv import load_dotenv
from openai import OpenAI, OpenAIError
from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

# ─────────────────────────────────────────────
# Config
# ─────────────────────────────────────────────

load_dotenv()

TELEGRAM_TOKEN: str = os.environ["TELEGRAM_TOKEN"]
OPENAI_API_KEY: str = os.environ["OPENAI_API_KEY"]

OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
MAX_HISTORY: int = int(os.getenv("MAX_HISTORY", "20"))   # messages kept per user
SYSTEM_PROMPT: str = os.getenv(
    "SYSTEM_PROMPT",
    "You are a helpful, friendly, and concise AI assistant. "
    "Reply in the same language the user writes in.",
)

# ─────────────────────────────────────────────
# Logging
# ─────────────────────────────────────────────

logging.basicConfig(
    format="%(asctime)s | %(levelname)-8s | %(name)s — %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# ─────────────────────────────────────────────
# OpenAI client
# ─────────────────────────────────────────────

openai_client = OpenAI(api_key=OPENAI_API_KEY)

# ─────────────────────────────────────────────
# In-memory conversation store  {user_id: [msg, ...]}
# ─────────────────────────────────────────────

conversations: dict[int, list[dict]] = defaultdict(list)


def get_history(user_id: int) -> list[dict]:
    """Return the conversation history for a user."""
    return conversations[user_id]


def append_message(user_id: int, role: str, content: str) -> None:
    """Append a message and trim to MAX_HISTORY (keep pairs intact)."""
    history = conversations[user_id]
    history.append({"role": role, "content": content})
    # Trim: keep at most MAX_HISTORY messages (even number keeps user/assistant pairs)
    if len(history) > MAX_HISTORY:
        conversations[user_id] = history[-MAX_HISTORY:]


def reset_history(user_id: int) -> None:
    """Clear the conversation history for a user."""
    conversations[user_id] = []


# ─────────────────────────────────────────────
# OpenAI interaction
# ─────────────────────────────────────────────

def ask_openai(user_id: int, user_text: str) -> str:
    """
    Send the full conversation (system + history + new message) to OpenAI
    and return the assistant's reply.
    """
    append_message(user_id, "user", user_text)

    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + get_history(user_id)

    logger.info("OpenAI request | user=%d | messages=%d", user_id, len(messages))

    response = openai_client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=messages,
        temperature=0.7,
        max_tokens=1024,
    )

    reply: str = response.choices[0].message.content.strip()
    append_message(user_id, "assistant", reply)

    logger.info(
        "OpenAI response | user=%d | tokens_used=%d",
        user_id,
        response.usage.total_tokens,
    )
    return reply


# ─────────────────────────────────────────────
# Telegram handlers
# ─────────────────────────────────────────────

async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /start — greet the user."""
    user = update.effective_user
    logger.info("/start | user=%d (%s)", user.id, user.username or "—")

    await update.message.reply_text(
        f"👋 Hi, {user.first_name}!\n\n"
        "I'm an AI assistant powered by OpenAI. Just send me a message and I'll reply.\n\n"
        "Commands:\n"
        "• /start — show this message\n"
        "• /reset — clear conversation history\n"
        "• /help  — show help"
    )


async def cmd_help(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /help."""
    await update.message.reply_text(
        "💡 *How to use*\n\n"
        "Just type any message — I'll answer using AI.\n"
        "I remember the last conversation context (up to "
        f"{MAX_HISTORY} messages).\n\n"
        "*Commands:*\n"
        "• /reset — forget the current conversation and start fresh\n"
        "• /start — introduction message",
        parse_mode="Markdown",
    )


async def cmd_reset(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /reset — clear conversation history."""
    user = update.effective_user
    reset_history(user.id)
    logger.info("/reset | user=%d", user.id)
    await update.message.reply_text(
        "🗑️ Conversation history cleared. Let's start fresh!"
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle plain text messages — call OpenAI and reply."""
    user = update.effective_user
    user_text = update.message.text.strip()

    if not user_text:
        return

    logger.info("Message | user=%d | text=%.80s", user.id, user_text)

    # Show typing indicator while waiting for OpenAI
    await context.bot.send_chat_action(
        chat_id=update.effective_chat.id,
        action=ChatAction.TYPING,
    )

    try:
        reply = ask_openai(user.id, user_text)
    except OpenAIError as exc:
        logger.error("OpenAI error | user=%d | %s", user.id, exc)
        reply = (
            "⚠️ Sorry, I couldn't reach the AI service right now. "
            "Please try again in a moment."
        )
    except Exception as exc:  # noqa: BLE001
        logger.exception("Unexpected error | user=%d | %s", user.id, exc)
        reply = "⚠️ An unexpected error occurred. Please try again."

    await update.message.reply_text(reply)


async def handle_unsupported(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """Handle non-text messages (photos, stickers, etc.)."""
    await update.message.reply_text(
        "🤔 I can only process text messages for now. Please send me text!"
    )


# ─────────────────────────────────────────────
# Error handler
# ─────────────────────────────────────────────

async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Log Telegram errors."""
    logger.error("Telegram error: %s", context.error, exc_info=context.error)


# ─────────────────────────────────────────────
# Entry point
# ─────────────────────────────────────────────

def main() -> None:
    logger.info("Starting bot | model=%s | max_history=%d", OPENAI_MODEL, MAX_HISTORY)

    app = Application.builder().token(TELEGRAM_TOKEN).build()

    # Commands
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("help", cmd_help))
    app.add_handler(CommandHandler("reset", cmd_reset))

    # Text messages
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # Non-text (photos, stickers, voice, etc.)
    app.add_handler(MessageHandler(~filters.TEXT, handle_unsupported))

    # Global error handler
    app.add_error_handler(error_handler)

    logger.info("Bot is running — press Ctrl+C to stop")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
