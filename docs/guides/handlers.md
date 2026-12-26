---
description: Register handlers for messages and other updates, control their order, stop the chain, and set timeouts.
---

# Handlers

A handler is an `async def` function that runs when something happens. It receives the client and the event.

```python
@client.on_message()
async def hello(client: Client, message: types.Message):
    await message.reply_text("Hello")
```

A function that is not `async` raises `TypeError` when you register it.

## Choose a decorator

| Decorator | Runs for | The second argument |
| --- | --- | --- |
| `on_message()` | Every new message | [`Message`][pytdbot.types.Message] |
| `on_command("/start")` | A message with this exact text | [`Message`][pytdbot.types.Message], see [Commands](commands.md) |
| `on_updateNewCallbackQuery()` | A press on a button | [`UpdateNewCallbackQuery`][pytdbot.types.UpdateNewCallbackQuery], see [Buttons](keyboards.md) |
| `on_updateChatMember()` | Someone joined, left or changed role | [`UpdateChatMember`][pytdbot.types.UpdateChatMember] |
| `on_update…()` | Any other update | That update |

There is one decorator for each of TDLib's {{ updates }} updates, named after it. The [list of updates](../reference/updates/index.md) shows what each one carries.

`on_message()` and `on_updateNewMessage()` listen to the same update. The first gives you the message, the second gives you the update that contains it as `update.message`.

For a bot, messages it sends itself do not reach handlers. For a [user account](../getting-started/user-accounts.md) they do.

## Order

All handlers that match an update run, one after the other, in the order you registered them. `position` changes the order. A smaller number runs earlier, and handlers without a position run last.

```python
@client.on_message()
async def second(client: Client, message: types.Message):
    print("second")


@client.on_message(position=0)
async def first(client: Client, message: types.Message):
    print("first")
```

Handlers of the same update wait for each other. Handlers of different updates run at the same time on other [workers](performance.md).

## Stop the chain

Raise `StopHandlers` and the handlers after this one do not run for this update.

```python
from pytdbot.exception import StopHandlers

BLOCKED = {1234567}


@client.on_message(position=0)
async def ignore_blocked(client: Client, message: types.Message):
    if message.from_id in BLOCKED:
        raise StopHandlers
```

## Before and after

An **initializer** runs before the handlers of an update and a **finalizer** runs after them, also when one of them raised `StopHandlers`. They run for every kind of update that has at least one handler, and receive the update itself. Pass `inner_object=True` to receive the message of a new message instead.

```python
import time
from contextvars import ContextVar

started: ContextVar[float] = ContextVar("started")


@client.initializer()
async def before(client: Client, update: types.Update):
    started.set(time.perf_counter())


@client.finalizer()
async def after(client: Client, update: types.Update):
    took = time.perf_counter() - started.get()
    print(f"{type(update).__name__} took {took * 1000:.0f} ms")
```

Everything that runs for one update shares its context variables, and other updates do not see them.

An initializer is also a good place for a check that applies to everything. If it raises `StopHandlers`, no handler runs.

## Errors and timeouts

An exception in a handler is logged with its traceback, and the next handler runs. It does not stop the client. For logs to appear, set up [`logging`](client.md#logging).

A handler may run as long as it wants. Give it a limit in seconds with `timeout`, or give all handlers one with `Client(default_handlers_timeout=30)`. When the time is over, the handler is cancelled and a warning is logged.

```python
@client.on_message(timeout=10)
async def slow(client: Client, message: types.Message):
    await asyncio.sleep(60)
```

## Without decorators

Use methods when the handlers are decided while the program runs.

```python
async def log(client: Client, message: types.Message):
    print(message.from_id, message.text)


client.add_handler(types.UpdateNewMessage, log, inner_object=True)
client.remove_handler(log)
```

`remove_handler` returns `True` when it removed something. For commands, use `add_command` and `remove_command`.

To register handlers in other files, before a client exists, see [Plugins](plugins.md).

Next: [Commands](commands.md).
