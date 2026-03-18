# 🤖 Telegram AI Bot

> Telegram-бот, который отвечает как ChatGPT и поддерживает полноценный диалог с памятью контекста.  
> Запускается из коробки — нужно вставить два токена в `.env` и запустить `python bot.py`.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)
![python-telegram-bot](https://img.shields.io/badge/python--telegram--bot-21.x-blue)
![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o--mini-green?logo=openai)
![License](https://img.shields.io/badge/license-MIT-lightgrey)

---

## 📋 Содержание

- [Возможности](#-возможности)
- [Архитектура](#-архитектура)
- [Структура проекта](#-структура-проекта)
- [Быстрый старт](#-быстрый-старт)
- [Где взять токены](#-где-взять-токены)
- [Настройки .env](#-настройки-env)
- [Команды бота](#-команды-бота)
- [Пример диалога](#-пример-диалога)
- [Деплой](#-деплой)
- [Промт для воспроизведения](#-промт-для-воспроизведения)

---

## ✨ Возможности

- 💬 Ответы через OpenAI GPT (gpt-4o-mini по умолчанию, легко меняется)
- 🧠 Память контекста диалога — бот помнит последние N сообщений на каждого пользователя
- 🔄 Команда `/reset` — сбросить историю и начать заново
- ⌨️ Индикатор набора текста пока бот думает
- 🛡️ Полная обработка ошибок (OpenAI недоступен, неверный токен и т.д.)
- 📋 Логирование всех событий с timestamp
- 🌍 Отвечает на любом языке (русский, английский и др.)
- ⚙️ Все параметры настраиваются через `.env` без изменения кода

---

## 🏗️ Архитектура

```
bot.py
│
├── Config ──────── переменные окружения (.env) через python-dotenv
├── Logging ─────── форматированные логи в stdout (timestamp | level | message)
│
├── conversations{} ─ dict {user_id → [messages]}
│   ├── append_message()  — добавить сообщение, обрезать до MAX_HISTORY
│   ├── get_history()     — получить историю пользователя
│   └── reset_history()   — очистить историю
│
├── ask_openai() ── system_prompt + история + новый запрос → OpenAI API → ответ
│
└── Telegram handlers (python-telegram-bot 21, asyncio)
    ├── /start   — приветствие с инструкцией
    ├── /help    — справка
    ├── /reset   — сброс истории диалога
    ├── text     → ask_openai() → reply
    └── non-text → "только текст"
```

**Стек:**
| Компонент | Библиотека | Версия |
|---|---|---|
| Telegram | `python-telegram-bot` | 21.x |
| OpenAI | `openai` | 1.5x |
| Конфиг | `python-dotenv` | 1.x |

**Почему `python-telegram-bot`, а не `aiogram`:** PTB v21 полностью async (asyncio), стабильный, polling работает без дополнительной настройки event loop. Для данного проекта — оптимальный выбор.

---

## 📁 Структура проекта

```
telegram-ai-bot/
├── bot.py                   # Весь код бота (единственный исполняемый файл)
├── requirements.txt         # Зависимости Python
├── .env.example             # Шаблон конфига — скопируй в .env и заполни
├── .gitignore               # Исключает .env, __pycache__, venv и др.
├── Dockerfile               # Docker-образ
├── docker-compose.yml       # Запуск через Docker Compose
├── LICENSE                  # MIT лицензия
├── CHANGELOG.md             # История изменений
├── CONTRIBUTING.md          # Гайд для контрибьюторов
├── deploy/
│   ├── tgbot.service        # systemd unit для деплоя на VPS
│   └── README.md            # Инструкция по деплою на сервер
├── .github/
│   └── workflows/
│       └── ci.yml           # GitHub Actions: линтинг при пуше
└── README.md                # Этот файл
```

---

## 🚀 Быстрый старт

### Требования
- Python **3.10+**
- pip

### Шаги

```bash
# 1. Клонируй репозиторий
git clone https://github.com/YOUR_USERNAME/telegram-ai-bot.git
cd telegram-ai-bot

# 2. Создай виртуальное окружение
python -m venv .venv
source .venv/bin/activate        # Linux / macOS
# .venv\Scripts\activate         # Windows

# 3. Установи зависимости
pip install -r requirements.txt

# 4. Создай файл .env из шаблона
cp .env.example .env

# 5. Открой .env и вставь свои токены
nano .env   # или любой текстовый редактор

# 6. Запусти бота
python bot.py
```

Ожидаемый вывод в консоли:
```
2024-01-15 12:00:00 | INFO     | __main__ — Starting bot | model=gpt-4o-mini | max_history=20
2024-01-15 12:00:01 | INFO     | __main__ — Bot is running — press Ctrl+C to stop
```

Открой Telegram, найди своего бота и напиши `/start` — он ответит.

---

## 🔑 Где взять токены

### Telegram Bot Token

1. Открой Telegram и найди **[@BotFather](https://t.me/BotFather)**
2. Отправь `/newbot`
3. Введи **имя бота** (например: `My AI Assistant`)
4. Введи **username** (например: `my_ai_bot`) — должен заканчиваться на `bot`
5. BotFather пришлёт токен вида:
   ```
   7412345678:AAF_xxxxxxxxxxxxxxxxxxxxxxxxxxx
   ```

### OpenAI API Key

1. Зайди на [platform.openai.com/api-keys](https://platform.openai.com/api-keys)
2. Нажми **"Create new secret key"**
3. Скопируй ключ вида `sk-proj-...` *(показывается только один раз!)*
4. ⚠️ На аккаунте должен быть положительный баланс: [платёжный раздел](https://platform.openai.com/settings/organization/billing)

---

## ⚙️ Настройки .env

```dotenv
# Обязательные
TELEGRAM_TOKEN=your_telegram_bot_token_here
OPENAI_API_KEY=your_openai_api_key_here

# Опциональные (показаны значения по умолчанию)
OPENAI_MODEL=gpt-4o-mini
MAX_HISTORY=20
SYSTEM_PROMPT=You are a helpful, friendly, and concise AI assistant. Reply in the same language the user writes in.
```

| Переменная | Обязательно | По умолчанию | Описание |
|---|---|---|---|
| `TELEGRAM_TOKEN` | ✅ | — | Токен бота от BotFather |
| `OPENAI_API_KEY` | ✅ | — | API ключ OpenAI |
| `OPENAI_MODEL` | ❌ | `gpt-4o-mini` | Модель: `gpt-4o`, `gpt-4-turbo`, `gpt-3.5-turbo` |
| `MAX_HISTORY` | ❌ | `20` | Количество сообщений в памяти на пользователя |
| `SYSTEM_PROMPT` | ❌ | (встроенный) | Роль и поведение AI |

---

## 🎮 Команды бота

| Команда | Описание |
|---|---|
| `/start` | Приветствие и список команд |
| `/help` | Справка по использованию |
| `/reset` | Сбросить историю диалога и начать заново |

---

## 💬 Пример диалога

```
Ты:  Привет! Расскажи про Python в одном предложении.

Бот: Python — это высокоуровневый язык программирования с чистым
     синтаксисом, широко применяемый в веб-разработке, науке о
     данных и автоматизации.

Ты:  А какой у него главный конкурент?

Бот: В области науки о данных — R, в веб-разработке —
     JavaScript/Node.js, а в системном программировании — Go и Rust.
     (бот помнит контекст — знает, что речь о Python)

Ты:  /reset

Бот: 🗑️ Conversation history cleared. Let's start fresh!

Ты:  О чём мы говорили?

Бот: У меня нет информации о предыдущем разговоре — история была
     сброшена. Чем могу помочь?
```

---

## 🚢 Деплой

### Docker (рекомендуется)

```bash
# Убедись, что .env заполнен
docker compose up -d

# Логи
docker compose logs -f
```

### VPS (systemd)

Подробная инструкция в [`deploy/README.md`](deploy/README.md).

```bash
sudo cp deploy/tgbot.service /etc/systemd/system/
sudo systemctl enable --now tgbot
sudo journalctl -u tgbot -f   # логи
```

---

## 📎 Промт для воспроизведения

Здесь два блока: оригинальный промт и исправленная версия, которая точнее описывает итоговый проект и при вставке в AI воспроизведёт его без дополнительных правок.

---

### Оригинальный промт (как был написан изначально)

```
Ты — опытный Python-разработчик и AI-инженер. Создай полностью готового к запуску Telegram-бота с AI.
Задача: Нужно реализовать Telegram-бота, который использует AI (например, OpenAI API) для общения с пользователем.
Требования:
1. Напиши ПОЛНЫЙ рабочий код без заглушек.
2. Бот должен работать "из коробки" после вставки токенов.
3. Используй Python.
4. Используй библиотеку python-telegram-bot (или aiogram — выбери лучший вариант).
5. Подключи AI через OpenAI API.
6. Реализуй:
   * обработку сообщений пользователя
   * ответ через AI
   * поддержку диалога (контекст / память хотя бы на сессию)
7. Добавь обработку ошибок (try/except).
8. Добавь логирование (logging).
9. Сделай код чистым и модульным.
Дополнительно:
* Добавь команду /start
* Добавь команду /reset (сброс контекста)
* Ограничь длину истории (например, последние N сообщений)
* Используй переменные окружения для токенов
Что обязательно включить:
1. Краткое описание архитектуры
2. Полный код (одним блоком)
3. requirements.txt
4. Инструкцию по запуску (пошагово)
5. Где взять:
   * Telegram Bot Token
   * OpenAI API Key
6. Пример работы
Важно:
* Код должен быть готов к копированию и запуску без доработок
* Не пиши "здесь нужно доделать"
* Не упрощай — сделай как production-ready (но без избыточной сложности)
Мой сценарий использования: Telegram-бот, который отвечает пользователю как ChatGPT и поддерживает диалог.
```

---

### ✅ Исправленный промт (точно воспроизводит этот проект)

> Скопируй и вставь в Claude — получишь точно такой же проект.

```
Ты — опытный Python-разработчик и AI-инженер.
Создай полностью готовый к запуску Telegram-бот с AI и полную структуру проекта для GitHub.

─── ЗАДАЧА ───────────────────────────────────────────────────────────────
Telegram-бот, который общается с пользователем как ChatGPT, поддерживает
многоходовой диалог с памятью контекста и готов к деплою на VPS или Docker.

─── ТЕХНИЧЕСКИЙ СТЕК ─────────────────────────────────────────────────────
- Python 3.10+
- python-telegram-bot 21.6 (async, polling)
- openai 1.51.0 (Chat Completions API)
- python-dotenv 1.0.1

─── КОД: bot.py ──────────────────────────────────────────────────────────
Единственный исполняемый файл. Реализуй:

1. Загрузку конфига из .env через python-dotenv
2. Логирование: format="%(asctime)s | %(levelname)-8s | %(name)s — %(message)s"
3. OpenAI клиент: openai.OpenAI(api_key=OPENAI_API_KEY)
4. Хранилище диалогов: conversations: dict[int, list[dict]] = defaultdict(list)
   - get_history(user_id) — вернуть историю
   - append_message(user_id, role, content) — добавить и обрезать до MAX_HISTORY
   - reset_history(user_id) — очистить
5. ask_openai(user_id, text) — собирает [system] + history + новое сообщение,
   вызывает openai.chat.completions.create(), логирует tokens_used, возвращает строку
6. Telegram handlers:
   - /start — персональное приветствие с именем (user.first_name), список команд
   - /help  — справка с Markdown-форматированием
   - /reset — сброс истории + подтверждение пользователю
   - text   — send_chat_action(TYPING), вызов ask_openai(), reply
   - non-text (фото, стикеры, голос и т.д.) — вежливый отказ
7. error_handler — логирует Telegram-ошибки
8. Обработка исключений в handle_message:
   - OpenAIError → понятное сообщение пользователю
   - Exception   → общее сообщение об ошибке
9. main() — регистрирует хендлеры, запускает app.run_polling()

─── ПЕРЕМЕННЫЕ ОКРУЖЕНИЯ ─────────────────────────────────────────────────
TELEGRAM_TOKEN   — обязательно
OPENAI_API_KEY   — обязательно
OPENAI_MODEL     — по умолчанию gpt-4o-mini
MAX_HISTORY      — по умолчанию 20 (чётное число, хранит пары user/assistant)
SYSTEM_PROMPT    — по умолчанию: helpful assistant, отвечает на языке пользователя

─── ФАЙЛЫ ПРОЕКТА ────────────────────────────────────────────────────────
Создай все файлы полностью, без заглушек:

bot.py                         — весь код бота (см. выше)
requirements.txt               — три строки: python-telegram-bot==21.6,
                                 openai==1.51.0, python-dotenv==1.0.1
.env.example                   — шаблон с комментариями на русском для всех 5 переменных
.gitignore                     — исключает .env, __pycache__, .venv, *.log и др.
Dockerfile                     — FROM python:3.12-slim, COPY + pip install + CMD
docker-compose.yml             — сервис bot, env_file: .env, restart: unless-stopped
LICENSE                        — MIT, год 2024, автор YOUR_NAME
CHANGELOG.md                   — раздел [1.0.0] с описанием фич
CONTRIBUTING.md                — гайд: fork → branch → commit → PR
deploy/tgbot.service           — systemd unit: WorkingDirectory, EnvironmentFile,
                                 ExecStart, Restart=always, RestartSec=5
deploy/README.md               — пошаговая инструкция деплоя на Ubuntu VPS
.github/workflows/ci.yml       — GitHub Actions: push/PR на main →
                                 setup-python 3.12 → pip install → flake8 bot.py
README.md                      — полная документация (см. ниже)

─── README.md ────────────────────────────────────────────────────────────
Язык: русский. Включи разделы:
1. Заголовок + описание одной строкой
2. Бейджи: Python 3.10+, python-telegram-bot 21.x, OpenAI GPT-4o-mini, MIT
3. Возможности — маркированный список (8 пунктов)
4. Архитектура — ASCII-схема структуры bot.py
5. Таблица структуры проекта (все 11 файлов/папок)
6. Быстрый старт — 6 шагов с bash-командами, ожидаемый вывод в консоли
7. Где взять токены — BotFather (5 шагов) + OpenAI (4 шага с предупреждением о балансе)
8. Настройки .env — dotenv-блок + таблица всех 5 переменных
9. Команды бота — таблица /start, /help, /reset
10. Пример диалога — показывает работу памяти контекста и эффект /reset
11. Деплой — Docker Compose (3 команды) + systemd (ссылка на deploy/README.md)
12. Промт для воспроизведения — оригинальный промт и этот исправленный
13. Лицензия — MIT

─── ВАЖНО ────────────────────────────────────────────────────────────────
- Никаких заглушек и "TODO"
- Код копируется и запускается без изменений после заполнения .env
- Комментарии в коде только на английском
- README и .env.example — на русском
```

---

## 📄 Лицензия

MIT — используй свободно.
