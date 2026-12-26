---
description: Run a bot on a server with systemd or Docker, keep its data, stop it cleanly, and back it up.
---

# Deployment

A bot does not need a web server, a domain or an open port. It connects to Telegram by itself, so any machine with internet access works.

## Before you start

- Read secrets from the environment, not from the code.
- Use an absolute path for `files_directory`, and keep it between restarts.
- Start the bot with `client.run()`. It stops cleanly on `SIGTERM`, which systemd and Docker send.
- Set up [`logging`](client.md#logging).

```python title="bot.py"
import asyncio
import logging
import os

from pytdbot import Client, types

logging.basicConfig(level=logging.INFO)

client = Client(
    token=os.environ["TOKEN"],
    api_id=int(os.environ["API_ID"]),
    api_hash=os.environ["API_HASH"],
    files_directory=os.environ.get("DATA", "data"),
    database_encryption_key=os.environ["DATABASE_KEY"],
)


@client.on_command("/start")
async def start(client: Client, message: types.Message):
    await message.reply_text("Hello")


asyncio.run(client.run())
```

## systemd

Put the secrets in a file that only root can read:

```ini title="/etc/mybot.env"
TOKEN=...
API_ID=...
API_HASH=...
DATABASE_KEY=...
```

```ini title="/etc/systemd/system/mybot.service"
[Unit]
Description=My bot
Wants=network-online.target
After=network-online.target

[Service]
User=mybot
WorkingDirectory=/opt/mybot
EnvironmentFile=/etc/mybot.env
Environment=DATA=/var/lib/mybot
StateDirectory=mybot
ExecStart=/opt/mybot/.venv/bin/python bot.py
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
```

```bash
sudo useradd --system mybot
sudo chmod 600 /etc/mybot.env
sudo systemctl enable --now mybot
journalctl -u mybot -f
```

## Docker

```dockerfile title="Dockerfile"
FROM python:3.13-slim
WORKDIR /app
RUN {{ pip }} --no-cache-dir "pytdbot[tdjson]"
COPY . .
ENV DATA=/data
VOLUME /data
CMD ["python", "bot.py"]
```

```bash
docker build -t mybot .
docker run -d --name mybot --restart unless-stopped \
  --env-file mybot.env -v mybot-data:/data --stop-timeout 30 mybot
```

- Keep `CMD` in brackets. Without them, a shell starts the bot and does not pass `SIGTERM` on.
- Use a `slim` image, not `alpine`. The ready builds of TDLib are for glibc.
- The volume keeps the session. Without it, the bot logs in again each time the container is created.

## Updates

Only one process can use a `files_directory`. Stop the old version before you start the new one. TDLib then receives the messages that arrived in between.

## Backups

Stop the bot, then copy `files_directory`. The folder contains the session, so whoever has it and the key can act as your bot or account. For a bot you can also skip the backup, because the token is enough to log in again.

Your own data, such as settings and users, belongs in your own database.

Next: [Multiple clients](multiple-clients.md).
