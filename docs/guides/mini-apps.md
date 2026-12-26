---
description: Open a Mini App from your bot, verify who opened it, and receive data from it.
---

# Mini Apps

A Mini App is a website that opens inside Telegram. You write it with any web technology. This guide covers the part of the bot. For the part in the browser, see [Telegram's documentation](https://core.telegram.org/bots/webapps).

## Open it

From a button under a message, in a private chat:

```python
keyboard = types.ReplyMarkupInlineKeyboard(
    rows=[
        [
            types.InlineKeyboardButton(
                text="Open the shop",
                type=types.InlineKeyboardButtonTypeWebApp(url="https://example.com/app"),
            )
        ]
    ]
)
await message.reply_text("Welcome!", reply_markup=keyboard)
```

From the menu button next to the text field:

```python
await client.setMenuButton(
    user_id=0,
    menu_button=types.BotMenuButton(text="Shop", url="https://example.com/app"),
)
```

`user_id=0` sets it for everyone. The address must use HTTPS.

## Check who opened it

The page receives `Telegram.WebApp.initData`, a string with the user and a signature. Send it to your server and check it there. Without this check, anyone can pretend to be anyone.

```python
import json

from pytdbot.exception import WebAppDataError
from pytdbot.utils import create_webapp_secret_key, parse_webapp_data

SECRET = create_webapp_secret_key("TOKEN")


def user_from(init_data: str) -> dict | None:
    try:
        data = parse_webapp_data(SECRET, init_data, max_data_age=3600)
    except WebAppDataError:
        return None
    return json.loads(data["user"])
```

The result is a dictionary of strings, as they were sent. `max_data_age` is how old the data may be, in seconds. The default is 60, which is short if people keep the app open. Each problem has its own exception:

| Exception | Meaning |
| --- | --- |
| `WebAppDataInvalid` | The signature or the date is missing. |
| `WebAppDataOutdated` | It is older than `max_data_age`. |
| `WebAppDataMismatch` | The signature is wrong. |

This function does not need a running client, so your web server can use it on its own.

## Receive data

An app that was opened from a **reply keyboard** can send a string back with `Telegram.WebApp.sendData()`. It closes the app and arrives as a message:

```python
@client.on_command("/form")
async def form(client: Client, message: types.Message):
    button = types.KeyboardButton(
        text="Fill in the form",
        type=types.KeyboardButtonTypeWebApp(url="https://example.com/form"),
    )
    await message.reply_text(
        "Tell me about you.",
        reply_markup=types.ReplyMarkupShowKeyboard(rows=[[button]], resize_keyboard=True),
    )


@client.on_message()
async def received(client: Client, message: types.Message):
    if isinstance(message.content, types.MessageWebAppDataReceived):
        await message.reply_text(f"You sent: {message.content.data}")
```

This data has no signature. Treat it like any text that a person types.

An app that was opened in another way talks to your server. If its data has a `query_id`, answer with a message in the name of the person:

```python
await client.answerWebAppQuery(
    web_app_query_id=query_id,
    result=types.InputInlineQueryResultArticle(
        id="order",
        title="Order",
        input_message_content=types.InputMessageText(
            text=types.FormattedText(text="I ordered a coffee.")
        ),
    ),
)
```

Next: [Any TDLib method](tdlib-methods.md).
