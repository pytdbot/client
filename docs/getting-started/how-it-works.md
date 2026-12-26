---
description: What TDLib and Pytdbot each do, how an update reaches your handler, and where data is stored.
---

# How it works

Pytdbot is a Python layer over [TDLib](https://core.telegram.org/tdlib), the library that Telegram publishes for building Telegram clients. Knowing which part does what makes the rest of this documentation easier to follow.

| TDLib | Pytdbot |
| --- | --- |
| Connects to Telegram and encrypts the traffic | Loads TDLib and runs it with asyncio |
| Keeps the session, users, chats and files on disk | Gives each method and object a typed Python version |
| Reconnects and catches up on what it missed | Runs your handlers |
| Uploads and downloads files | Adds shortcuts such as `message.reply_text` |

There is no Bot API server in between. Your program is a full Telegram client, for a bot and for an account.

## From an update to your handler

1. Telegram sends something new, and TDLib turns it into an **update** such as `updateNewMessage`.
2. Pytdbot puts the update in a queue if you have a handler for it.
3. A worker takes it from the queue and runs your handlers in order.
4. Your handler awaits a request. While it waits, the other workers go on.

There are five workers by default, so five updates can be in progress at once. [Performance](../guides/performance.md) explains when to change that.

## Requests

Every method is a coroutine. The answer is an object, or a [`types.Error`][pytdbot.types.Error] when Telegram refuses:

```python
chat = await client.getChat(chat_id=chat_id)
if not chat:
    print(chat.code, chat.message)
else:
    print(chat.title)
```

Pytdbot does not raise an exception here. Check the result when you depend on it. See [Errors](../guides/errors.md).

## Three ways to call Telegram

They do the same work. Take the first one that does what you need.

| Way | Example | Use it for |
| --- | --- | --- |
| Shortcuts on objects | `await message.reply_text("Hi")` | Answering something you received. |
| Methods of the client in Pytdbot | `await client.sendTextMessage(chat_id, "Hi")` | Sending to a chat you know the id of. |
| Methods of TDLib | `await client.getChat(chat_id=chat_id)` | Everything else, {{ methods }} methods. |

TDLib names are in `camelCase`, and so are their Python versions. The names in [Telegram's documentation](https://core.telegram.org/tdlib/docs/) are the names you use here.

## What is on disk

`files_directory` contains TDLib's database, the session, and downloaded files.

- One running client per folder. TDLib locks it. A second client waits about ten seconds for the lock, then its login fails.
- The database is encrypted with `database_encryption_key`. With another key, TDLib cannot open it.
- If a bot loses the folder, it logs in again with the token.

Next: [the guides](../guides/index.md).
