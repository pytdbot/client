---
description: How workers and the queue handle updates, how to choose their size, and how to avoid blocking.
---

# Performance

## Workers

Updates wait in a queue, and workers take them out. By default there are five, so five updates are handled at the same time. A worker is busy until all handlers of its update are done, also while they wait for something.

```python
client = Client(
    token="TOKEN",
    api_id=0,
    api_hash="API_HASH",
    files_directory="bot",
    database_encryption_key="KEY",
    workers=50,
)
```

Suppose a handler waits half a second for a website, and 12 people write at once:

| `workers` | Everyone has an answer after |
| --- | --- |
| `1` | 6 seconds |
| `5` | 1.5 seconds |
| `None` | 0.5 seconds |

A worker costs very little. If your handlers wait for databases or other services, use 50 or more.

`workers=None` starts every update at once. It is the fastest, but nothing holds back a sudden wave of messages, so your database gets all of them together.

!!! note "Order between messages"
    With more than one worker, two messages of the same person can be handled at the same time, and the second may finish first. If your bot depends on the order, use a lock for each chat.

```python
from collections import defaultdict

locks = defaultdict(asyncio.Lock)


@client.on_message()
async def in_order(client: Client, message: types.Message):
    async with locks[message.chat_id]:
        await message.reply_text("One at a time.")
```

## The queue

`queue_size` is how many updates may wait, 1000 by default. If it is full, new updates are dropped for your handlers and a warning is logged:

```text
Update queue full. Dropping updates for user handlers.
```

The answers to your requests do not go through this queue, so running handlers are not affected. If you see the warning, add workers or make the handlers faster. A larger queue only helps with short peaks. `queue_size=0` removes the limit, and the memory can then grow.

Updates that no handler listens to do not take a place while others wait.

## Do not block

All handlers share one thread. A slow function that is not `async` stops the whole bot. Move it to a thread, or to another process if it needs the CPU:

```python
import time


def make_thumbnail(path: str) -> str:
    time.sleep(1)
    return path


@client.on_command("/thumbnail")
async def thumbnail(client: Client, message: types.Message):
    path = await asyncio.to_thread(make_thumbnail, "fountain.jpg")
    await message.reply_photo(types.InputFileLocal(path=path))
```

The usual causes are `time.sleep`, `requests`, and database drivers without `async`.

## Do several things at once

```python
chat, member = await asyncio.gather(message.getChat(), message.getChatMember())
```

For work that takes long, answer first and continue in a task. The worker is then free. Keep a reference, or Python may remove the task before it ends:

```python
tasks = set()


async def convert(message: types.Message):
    await asyncio.sleep(60)
    await message.reply_text("Your video is ready.")


@client.on_command("/convert")
async def start(client: Client, message: types.Message):
    task = asyncio.create_task(convert(message))
    tasks.add(task)
    task.add_done_callback(tasks.discard)
    await message.reply_text("This takes a minute.")
```

## Small things that help

- Use [`on_command`](commands.md) for commands. It finds the handler at once, while filters are tried one after the other.
- Install a faster JSON library: `pip install orjson`. Pytdbot uses `orjson`, then `ujson`, then Python's own.
- Send media by [remote id](media.md#where-the-file-comes-from) instead of uploading it again.
- When one process is not enough, scale the bot over many workers with a [TDLib Server](tdlib-server.md).

Next: [Deployment](deployment.md).
