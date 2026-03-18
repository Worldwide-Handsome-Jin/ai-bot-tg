# Deploy to VPS (Ubuntu / Debian)

## 1. Upload project

```bash
scp -r ../telegram-ai-bot user@YOUR_SERVER_IP:/opt/telegram-ai-bot
```

## 2. On the server

```bash
cd /opt/telegram-ai-bot
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
nano .env          # вставь токены
```

## 3. Install systemd service

```bash
sudo cp deploy/tgbot.service /etc/systemd/system/tgbot.service
# Edit WorkingDirectory/User if needed
sudo systemctl daemon-reload
sudo systemctl enable --now tgbot
```

## 4. Useful commands

```bash
sudo systemctl status tgbot       # статус
sudo journalctl -u tgbot -f       # логи в реальном времени
sudo systemctl restart tgbot      # перезапуск
sudo systemctl stop tgbot         # остановить
```
