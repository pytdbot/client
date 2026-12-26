---
description: Answer inline queries with results, page through them, and edit messages sent from inline mode.
---

# Inline mode

With inline mode, people type `@your_bot` and some words in any chat, and choose one of your results. The bot does not have to be in that chat.

Turn it on first: send `/setinline` to [@BotFather](https://t.me/BotFather).

```python
@client.on_updateNewInlineQuery()
async def search(client: Client, update: types.UpdateNewInlineQuery):
    words = update.query or "nothing"
    await update.answer(
        [
            types.InputInlineQueryResultArticle(
                id="shout",
                title="Shout it",
                description=words.upper(),
                input_message_content=types.InputMessageText(
                    text=types.FormattedText(text=words.upper())
                ),
            )
        ]
    )
```

A query arrives while the person is typing, so answer quickly. `title` and `description` are what they see in the list. `input_message_content` is the message that is sent when they choose the result.

## Results

| Result | Use it for |
| --- | --- |
| `InputInlineQueryResultArticle` | Text, with a title and a small picture |
| `InputInlineQueryResultPhoto` | A JPEG photo from a URL, up to 5 MB |
| `InputInlineQueryResultAnimation`, `…Video` | GIFs and videos |
| `InputInlineQueryResultAudio`, `…VoiceNote`, `…Document` | Music, voice and files |
| `InputInlineQueryResultLocation`, `…Venue`, `…Contact` | Places and contacts |

An answer can have up to 50 results, and each needs an `id` that is different from the others. The [reference](../reference/classes/InputInlineQueryResult.md) lists all of them.

For formatted text, parse it first:

```python
text = await client.parseText("<b>Hello</b>", parse_mode="html")
if text:
    content = types.InputMessageText(text=text)
```

## Pages and cache

```python
CITIES = [f"City {number}" for number in range(200)]


@client.on_updateNewInlineQuery()
async def cities(client: Client, update: types.UpdateNewInlineQuery):
    start = int(update.offset or 0)
    page = CITIES[start : start + 50]
    await update.answer(
        [
            types.InputInlineQueryResultArticle(
                id=name,
                title=name,
                input_message_content=types.InputMessageText(
                    text=types.FormattedText(text=name)
                ),
            )
            for name in page
        ],
        next_offset=str(start + 50) if start + 50 < len(CITIES) else "",
        cache_time=300,
    )
```

- When the person scrolls down, Telegram sends the same query again with your `next_offset` in `update.offset`. An empty string means that there is no more.
- `cache_time` is how many seconds Telegram may give the same answer to other people without asking you. The default in Pytdbot is `0`.
- Pass `is_personal=True` when the results depend on who asks.

## Edit the message later

Telegram tells you which result was chosen if you turn on `/setinlinefeedback` in [@BotFather](https://t.me/BotFather). The message has no chat id. It has an inline message id, and only when it was sent with an inline keyboard.

```python
@client.on_updateNewChosenInlineResult()
async def chosen(client: Client, update: types.UpdateNewChosenInlineResult):
    print(update.sender_user_id, "chose", update.result_id)
    if update.inline_message_id:
        print("It can be edited as", update.inline_message_id)
```

A press on a button of such a message arrives as `updateNewInlineCallbackQuery`. It has the same methods as [any other press](keyboards.md#answer-a-press):

```python
@client.on_updateNewInlineCallbackQuery()
async def pressed(client: Client, query: types.UpdateNewInlineCallbackQuery):
    await query.edit_message_text("Changed")
    await query.answer("")
```

## Guest queries

People can also mention your bot in a chat it is not in, and get an answer there. This arrives as `updateNewGuestQuery`, with the message that mentions the bot.

```python
@client.on_updateNewGuestQuery()
async def guest(client: Client, query: types.UpdateNewGuestQuery):
    sent = await query.answer_text("Let me check…", title="Answer")
    if sent:
        await sent.edit_text("Yes, it is open until ten.")
```

There is an `answer_…` method for photos and other media too, listed in the [reference](../reference/helpers/index.md). Media comes from a URL.

Next: [Payments](payments.md).
