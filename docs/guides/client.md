---
description: Every setting of the client, how it starts and stops, its state, logging, proxies and TDLib options.
---

# Client

```python
client = Client(
    token="TOKEN",
    api_id=0,
    api_hash="API_HASH",
    files_directory="bot",
    database_encryption_key="KEY",
    default_parse_mode="html",
)
```

Keep the token and the hash out of your code. Read them from the environment with `os.environ["TOKEN"]`.

## Settings

| Setting | Default | What it is |
| --- | --- | --- |
| `token` | | The bot token from [@BotFather](https://t.me/BotFather). Leave it out for a user account. |
| `api_id`, `api_hash` | | Your application, from [my.telegram.org](https://my.telegram.org/apps). |
| `files_directory` | | The folder for the session, the database and downloads. |
| `database_encryption_key` | | The key that encrypts the database. Keep it: another key cannot open it. |
| `user_bot` | `False` | Log in as a [user account](../getting-started/user-accounts.md). |
| `default_parse_mode` | `None` | `"html"`, `"markdown"` or `"markdownv2"`. |
| `plugins` | `None` | Load handlers from a [folder](plugins.md). |

These change how updates are handled. See [Performance](performance.md):

| Setting | Default | What it is |
| --- | --- | --- |
| `workers` | `5` | How many updates are handled at the same time. `None` removes the limit. |
| `queue_size` | `1000` | How many updates may wait. `0` removes the limit. |
| `default_handlers_timeout` | `None` | Seconds a handler may run. |
| `load_messages_before_reply` | `False` | Load the message before replying to it. |

And these change TDLib:

| Setting | Default | What it is |
| --- | --- | --- |
| `lib_path` | `None` | Path to your own `tdjson` library. |
| `options` | `None` | A dictionary of [TDLib options](#tdlib-options). |
| `use_file_database` | `True` | Remember downloaded and uploaded files after a restart. |
| `use_chat_info_database` | `True` | Remember users and chats after a restart. |
| `use_message_database` | `False` | Remember messages after a restart. |
| `use_test_dc` | `False` | Use Telegram's test servers. |
| `td_verbosity`, `td_log` | `2`, `None` | [TDLib's own log](#logging). |
| `nats_url`, `instance_id`, `no_updates` | | For a [TDLib Server](tdlib-server.md). |

## Start and stop

`run()` starts the client, waits until it is stopped, and closes TDLib. Stop it with <kbd>Ctrl</kbd>+<kbd>C</kbd> or `SIGTERM`.

```python
asyncio.run(client.run())
```

To do something of your own, use the client as a context manager:

```python
async def main():
    async with client:
        await client.sendTextMessage(chat_id, "The server is up")
        await client.idle()


asyncio.run(main())
```

Without `idle()`, the client stops at the end of the block. This is right for a script that sends one message. Only `run()` listens for `SIGTERM`, so prefer it for a bot that runs as a service.

`start()` returns when the login is complete, and raises `AuthorizationError` when Telegram refuses the token. For user accounts it returns before the login, because the code has to come from a person.

`stop()` closes TDLib properly and cancels handlers that are still running. Always let it finish, because TDLib writes its database while closing.

## Its state

| Property | What it is |
| --- | --- |
| `client.me` | The [`User`][pytdbot.types.User] that is logged in. |
| `client.is_running` | It is started. |
| `client.is_authenticated` | It is logged in. |
| `client.connection_state` | Such as `connectionStateReady`. |
| `client.options` | TDLib's current options, such as `my_id`. |

## Logging

Pytdbot uses Python's `logging` and shows nothing until you set it up:

```python
import logging

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s"
)
```

`DEBUG` also prints every request and update.

TDLib has its own log. `td_verbosity` goes from `0`, fatal errors only, to `5` and more for everything. Write it to a file:

```python
client = Client(
    token="TOKEN",
    api_id=0,
    api_hash="API_HASH",
    files_directory="bot",
    database_encryption_key="KEY",
    td_verbosity=2,
    td_log=types.LogStreamFile(path="tdlib.log", max_file_size=50 * 1024**2),
)
```

## TDLib options

`options` are set before the client starts. Values are strings, whole numbers or booleans.

```python
client = Client(
    token="TOKEN",
    api_id=0,
    api_hash="API_HASH",
    files_directory="bot",
    database_encryption_key="KEY",
    options={"use_storage_optimizer": True, "ignore_inline_thumbnails": True},
)
```

[Telegram's list](https://core.telegram.org/tdlib/options) explains each one. `use_storage_optimizer` lets TDLib delete old files on its own.

## Proxy

```python
await client.addProxy(
    proxy=types.Proxy(
        server="127.0.0.1",
        port=1080,
        type=types.ProxyTypeSocks5(username="", password=""),
    ),
    enable=True,
    comment="",
)
```

TDLib remembers proxies in its database, so add one once. If Telegram cannot be reached without it, call `await client.start(wait_login=False)` and add the proxy before the login.

Next: [Errors](errors.md).
