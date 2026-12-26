---
description: Scale one bot horizontally. TDLib runs as a server and shares the bot's updates between many workers.
---

# TDLib Server

A normal client contains TDLib, so one process does everything. [TDLib Server](https://github.com/pytdbot/tdlib-server) scales one bot horizontally: TDLib runs once, as a separate program, and shares the bot's updates between as many workers as you start. A worker here is a Pytdbot process with your handlers. It connects through [NATS](https://nats.io), a message broker, from the same machine or another one.

Use it when one process is not enough, or when you want to restart your code while TDLib stays connected. For most bots, one process with a higher [`workers`](performance.md) setting is enough.

```text
Telegram ── TDLib Server ── NATS ──┬── worker 1
                                   ├── worker 2
                                   └── worker 3
```

## Start the server

You need Go 1.27 or newer, a build of [TDLib](https://github.com/tdlib/td#building), and a [NATS server](https://docs.nats.io/running-a-nats-service/introduction/installation).

```bash
git clone https://github.com/pytdbot/tdlib-server
cd tdlib-server
make build
```

If TDLib is not installed system-wide, build with `TDLIB_DIR="/path/to/tdlib" make build`.

Put the token, `api_id` and `api_hash` in `config.ini`, then start both programs:

```bash
nats-server -a 127.0.0.1
tdlib-server --config config.ini
```

!!! warning "Keep NATS private"
    Whoever can reach NATS can control your bot. Listen on `127.0.0.1` or a private network, and turn on [authentication](https://docs.nats.io/running-a-nats-service/configuration/securing_nats) if other machines connect.

## Connect Pytdbot

```bash
{{ pip }} "pytdbot[nats]"
```

```python
import asyncio

from pytdbot import Client, types

client = Client(token="TOKEN", nats_url="nats://127.0.0.1:4222")


@client.on_message()
async def echo(client: Client, message: types.Message):
    if message.text:
        await message.reply_text(message.text)


asyncio.run(client.run())
```

Handlers do not change. Start the same program once for each worker you want. NATS gives each new message, button press and so on to one of them, so no two workers answer the same message. To scale up, start another one.

## What is different

- TDLib's settings, such as `files_directory` and `options`, are in the server's `config.ini`.
- What a worker keeps in memory is its own, and the next message of a user may go to another worker. Keep shared data in a database.
- `workers` and `queue_size` are not used. Every update starts at once, as with `workers=None`.
- Files are on the server's machine. `InputFileLocal` and the path of a download refer to it.
- `stop()` disconnects this worker. The server and the other workers go on.
- If NATS goes away, Pytdbot reconnects for as long as it takes.

| Setting | What it is |
| --- | --- |
| `nats_url` | The address of NATS. |
| `instance_id` | A name for this worker, shown in NATS. Random by default. |
| `no_updates` | `True` for a process that only sends requests, such as a website. |

`await client.getServerStats()` returns numbers about the server.

Next: [Recipes](recipes.md).
