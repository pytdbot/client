---
description: Create a bot, get your API key, and run a Telegram bot in async Python in about 20 lines.
---

# Quickstart

This bot greets people and counts the words they send. You need three things before you run it.

## Get your keys

1. Open [@BotFather](https://t.me/BotFather) in Telegram, send `/newbot`, and follow the steps. It gives you the bot **token**.
2. Log in at [my.telegram.org](https://my.telegram.org/apps) and create an application. It gives you an **api_id** and an **api_hash**.

The token belongs to the bot. The API key belongs to your application, and you can use the same one for all your bots.

!!! warning "Keep them secret"
    Anyone with the token controls the bot. Read the values from environment variables or a file that is not in your repository. If a token leaks, replace it with `/revoke` in BotFather.

## Write the bot

```python title="bot.py"
import asyncio
import os

from pytdbot import Client, types

client = Client(
    token=os.environ["BOT_TOKEN"],
    api_id=int(os.environ["API_ID"]),
    api_hash=os.environ["API_HASH"],
    files_directory="bot",
    database_encryption_key=os.environ["DATABASE_KEY"],
)


@client.on_command("/start")
async def start(client: Client, message: types.Message):
    name = await message.mention()
    await message.reply_text(f"Hi {name}! Send me some text.", parse_mode="html")


@client.on_message()
async def count(client: Client, message: types.Message):
    if message.text and not message.text.startswith("/"):
        await message.reply_text(f"That is {len(message.text.split())} words.")


asyncio.run(client.run())
```

| Argument | What it is |
| --- | --- |
| `token` | The token from BotFather. |
| `api_id`, `api_hash` | Your API key. |
| `files_directory` | The folder where TDLib keeps its database and downloaded files. Each bot needs its own. |
| `database_encryption_key` | A password you choose. TDLib encrypts its database with it, so use the same one every time. |

## Run it

=== "Linux and macOS"

    ```bash
    export BOT_TOKEN="123456:ABC" API_ID="12345" API_HASH="abcdef" DATABASE_KEY="choose-one"
    python bot.py
    ```

=== "Windows"

    ```powershell
    $env:BOT_TOKEN="123456:ABC"; $env:API_ID="12345"; $env:API_HASH="abcdef"; $env:DATABASE_KEY="choose-one"
    python bot.py
    ```

Open your bot in Telegram and send `/start`. Press Ctrl+C to stop it.

If nothing happens, turn on logging above the client and run it again. Pytdbot reports logins, connection changes and handler errors there.

```python
import logging

logging.basicConfig(level=logging.INFO)
```

## What the code does

- `@client.on_command("/start")` calls the function when a message is exactly `/start`. See [Commands](../guides/commands.md).
- `@client.on_message()` calls it for every new message, `/start` included. That is why `count` skips commands.
- `message.reply_text` replies in the same chat. Media, buttons and formatting work the same way. See [Sending messages](../guides/sending.md).
- `client.run()` logs in, then waits until you stop it.

Handlers are always `async def`, and they receive the client and the event.

Next: [how it works](how-it-works.md), or go straight to the [guides](../guides/index.md).
