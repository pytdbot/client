---
description: Split a bot into files that Pytdbot finds and loads by itself.
---

# Plugins

A plugin is a Python file with handlers. Pytdbot loads every file of a folder when you create the client.

```text
bot.py
plugins/
    start.py
    admin/
        ban.py
```

```python title="bot.py"
import asyncio

from pytdbot import Client, types

client = Client(
    token="TOKEN",
    api_id=0,
    api_hash="API_HASH",
    files_directory="bot",
    database_encryption_key="KEY",
    plugins=types.Plugins(folder="plugins"),
)

asyncio.run(client.run())
```

```python title="plugins/start.py"
from pytdbot import Client, types


@Client.on_command("/start")
async def start(client: Client, message: types.Message):
    await message.reply_text("Hello")
```

In a plugin, use the decorators on the class, `@Client`, because the client does not exist yet. All [decorators](handlers.md) work this way, with the same options.

Run the bot from the folder that contains `plugins`, because the files are imported as `plugins.start` and `plugins.admin.ban`.

## Choose what to load

`include` loads only the files you name, and `exclude` loads all others. Write the name as you would import it, with the folder:

```python
types.Plugins(folder="plugins", include=["plugins.start", "plugins.admin.ban"])
types.Plugins(folder="plugins", exclude=["plugins.experiments"])
```

If you give both, `include` is used and `exclude` is ignored.

## Order and errors

Files are loaded in alphabetical order, and handlers in the order they appear. Use [`position`](handlers.md#order) when the order matters.

If a file cannot be imported, the error is logged and the other files are loaded. The log also says how many handlers were found, so set up [`logging`](client.md#logging).

## Share things between plugins

Put what they share in a normal module next to `bot.py`, not in the plugins folder:

```python title="filters.py"
from pytdbot import filters

private = filters.create(lambda client, message: message.chat_id > 0)
```

For objects that belong to the client, such as a database connection, make a subclass:

```python
class Bot(Client):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.visits = 0


@Client.on_message()
async def count(client: Bot, message: types.Message):
    client.visits += 1
```

## Reload while you work

`client.reload_plugins()` imports the files again without a restart. Use it only during development. Handlers that you registered outside of plugins stay.

Next: [Performance](performance.md).
