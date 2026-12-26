---
description: Reply to messages or send them to any chat, choose how they arrive, and edit them later.
---

# Sending messages

There are two ways to send. Both take the same options.

```python
await message.reply_text("Hello")
await client.sendTextMessage(chat_id, "Hello")
```

`reply_text` answers a message, in its chat and [topic](#topics). `sendTextMessage` sends to a chat id.

| Kind | Reply | Send |
| --- | --- | --- |
| Text | `reply_text` | `sendTextMessage` |
| Photo | `reply_photo` | `sendPhoto` |
| Video | `reply_video` | `sendVideo` |
| GIF | `reply_animation` | `sendAnimation` |
| File | `reply_document` | `sendDocument` |
| Music | `reply_audio` | `sendAudio` |
| Voice message | `reply_voice` | `sendVoice` |
| Round video | `reply_video_note` | `sendVideoNote` |
| Sticker | `reply_sticker` | `sendSticker` |
| Album | `reply_album` | `sendAlbum` |
| [Rich message](rich-messages.md) | `reply_rich_message` | `sendRichMessage` |
| [Invoice](payments.md) | `reply_invoice` | `sendInvoice` |

For photos, videos and files, see [Media and files](media.md).

## Which chats

A bot can send to a person who has started it, and to groups and channels it is in. `chat_id` is always a number. To use a public username, look it up first:

```python
chat = await client.searchPublicChat(username="telegram")
if chat:
    print(chat.id, chat.title)
```

## The result

`await` returns when Telegram has accepted the message, so the result has its final id. If Telegram refuses, you get a [`types.Error`][pytdbot.types.Error] instead.

```python
sent = await client.sendTextMessage(chat_id, "Your order is ready")
if not sent:
    print("Not sent:", sent.message)
else:
    print("Sent as", sent.id)
```

This matters most when you send first, for example because the person blocked the bot. [Errors](errors.md) shows how to wait when you send too fast.

## Common options

| Option | Default | What it does |
| --- | --- | --- |
| `parse_mode` | `default_parse_mode` of the client | `"html"`, `"markdown"` or `"markdownv2"`, see [Text formatting](formatting.md). |
| `reply_markup` | `None` | [Buttons or a keyboard](keyboards.md). |
| `disable_notification` | `False` | The message arrives without a sound. |
| `protect_content` | `False` | People cannot forward or save the message. For bots. |
| `topic_id` | `None` | The [topic](#topics) to send to. |
| `reply_to_message_id` | `0` | The message to reply to, in the `send…` methods. |
| `no_reply` | `False` | In the `reply_…` methods, send to the same chat without quoting the message. |

The [reference](../reference/helpers/index.md) lists every option of every method.

## Link previews

Telegram shows a preview of the first link in the text. Turn it off, or decide how it looks:

```python
await message.reply_text("https://telegram.org", disable_web_page_preview=True)
await message.reply_text(
    "Read this first",
    url="https://telegram.org/faq",
    force_small_media=True,
    show_above_text=True,
)
```

`url` chooses the page of the preview. It does not have to appear in the text.

## Edit a message

```python
sent = await message.reply_text("Working…")
await sent.edit_text("Done")
```

Without the message object, use its ids:

```python
await client.editTextMessage(chat_id=chat_id, message_id=message_id, text="Done")
```

An edit replaces everything, including the buttons. Pass `reply_markup` again to keep them.

## Topics

Groups can have topics. A reply goes to the topic of the message it answers. To send to a topic yourself, pass its id:

```python
await client.sendTextMessage(
    chat_id, "Welcome", topic_id=types.MessageTopicForum(forum_topic_id=topic_id)
)
```

## Quote a part

```python
await message.reply_text(
    "This part is wrong",
    quote=types.InputTextQuote(
        text=types.FormattedText(text="the earth is flat"), position=0
    ),
)
```

The quote must be in the original message. `position` is where it begins, and Telegram uses it to find the right one.

## Only one person sees it

In a group, a bot can send an **ephemeral** message that only one member sees. Pass `ephemeral=True` to reply to the sender this way, or `receiver_user_id` to choose who:

```python
await message.reply_text("Only you can see this.", ephemeral=True)
```

[Button presses](keyboards.md#answer-only-the-person-who-pressed) can be answered the same way.

## Everything else

Polls, dice, locations and other content have no shortcut. Send them with `sendMessageWithContent`, which takes any [`InputMessageContent`][pytdbot.classes.InputMessageContent]:

```python
await client.sendMessageWithContent(chat_id, types.InputMessageDice(emoji="🎲"))
await client.sendMessageWithContent(
    chat_id,
    types.InputMessagePoll(
        question=types.FormattedText(text="Lunch?"),
        options=[
            types.InputPollOption(text=types.FormattedText(text="Kabsa")),
            types.InputPollOption(text=types.FormattedText(text="Falafel")),
        ],
        type=types.InputPollTypeRegular(),
    ),
)
```

Next: [Text formatting](formatting.md).
