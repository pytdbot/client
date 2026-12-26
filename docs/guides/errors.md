---
description: Check the result of a request, wait when Telegram limits you, and see which exceptions Pytdbot raises.
---

# Errors

A request that fails does not raise an exception. It returns a [`types.Error`][pytdbot.types.Error] with a `code` and a `message`.

```python
chat = await client.getChat(chat_id=chat_id)
if not chat:
    print(chat.code, chat.message)
    return
print(chat.title)
```

An `Error` is false and every other object is true, so `if not chat:` is the whole check. Your editor and type checker understand it too: after it, `chat` is a `Chat`.

`isinstance(chat, types.Error)` and `chat.is_error` do the same.

If you skip the check and the request failed, `chat.title` raises `AttributeError`. It is logged, and the handler ends there.

## When to check

- When you use the result.
- When you send first, because people block bots and leave groups.
- When the next step only makes sense if this one worked, such as a refund.

A reply whose failure changes nothing needs no check.

## Codes

| Code | Usual meaning |
| --- | --- |
| `400` | The request is wrong, or something was not found. The message says what. |
| `401` | The session is not valid any more. |
| `403` | You are not allowed, for example because the person blocked the bot. |
| `404` | The method cannot be used now, or the thing does not exist. |
| `406` | Do not show the message to people. |
| `429` | Too many requests. Wait. |

Telegram may change the texts and codes, so do not build logic on the exact text.

## Too many requests

`limited_seconds` is how long Telegram asks you to wait. For everything else it is `0`.

```python
async def send(client: Client, chat_id: int, text: str):
    while True:
        sent = await client.sendTextMessage(chat_id, text)
        if not sent.limited_seconds:
            return sent
        await asyncio.sleep(sent.limited_seconds)
```

It is better to stay under the limits. Telegram's [advice for bots](https://core.telegram.org/bots/faq#my-bot-is-hitting-limits-how-do-i-avoid-this) is about one message per second in a chat, 20 per minute in a group, and 30 per second in total. The [recipe for announcements](recipes.md#send-to-many-people) does this.

## Exceptions

| Exception | When |
| --- | --- |
| `ValueError` | The request cannot be built, for example an unknown `parse_mode` or a button with more than 64 bytes. |
| `TypeError` | An argument has the wrong name, or a handler is not `async`. |
| `RuntimeError` | The client is closed. |
| `AuthorizationError` | Telegram refused the login of a bot, raised by `start()` and `run()`. |

`AuthorizationError` is in `pytdbot.exception`, together with [`StopHandlers`](handlers.md#stop-the-chain) and the errors of [Mini Apps](mini-apps.md#check-who-opened-it).

## In handlers

Pytdbot logs an exception in a handler with its traceback and goes on. Set up [`logging`](client.md#logging), or you will not see it.

To tell people that something went wrong, catch it in the handler:

```python
import logging


@client.on_command("/report")
async def report(client: Client, message: types.Message):
    try:
        await message.reply_document(types.InputFileLocal(path=await make_report()))
    except Exception:
        logging.exception("The report failed")
        await message.reply_text("Something went wrong. Please try again later.")
```

Next: [Plugins](plugins.md).
