---
description: Read the text, media, sender and reply of a message, and edit, delete, pin, forward or react to it.
---

# Messages

A [`Message`][pytdbot.types.Message] has TDLib's fields and Pytdbot's [shortcuts](../reference/helpers/index.md#Message). This guide covers the ones you use most.

## What it says

```python
@client.on_message()
async def read(client: Client, message: types.Message):
    if message.text:
        print("Text:", message.text)
    elif message.caption:
        print("Caption:", message.caption)
```

`message.text` is `""` when the message is not a text message, and `message.caption` holds the text under a photo, video or file. Both are plain text. Formatting is in `message.entities` and `message.caption_entities`.

To keep the formatting, turn the message back into HTML:

```python
from pytdbot import utils

html = utils.message_to_html(message)
await message.reply_text(html, parse_mode="html")
```

## What kind it is

`message.content` is a different type for each kind of message.

```python
@client.on_message()
async def kinds(client: Client, message: types.Message):
    match message.content:
        case types.MessagePhoto():
            await message.reply_text("A photo")
        case types.MessageLocation(location=place):
            await message.reply_text(f"{place.latitude}, {place.longitude}")
        case types.MessageChatAddMembers():
            await message.reply_text("Welcome!")
```

The [content types](../reference/classes/MessageContent.md) include service messages too, such as a new title or a pinned message.

## Who sent it, and where

| You want | Use |
| --- | --- |
| The id of the sender | `message.from_id` |
| The sender's name and profile | `await message.getUser()` |
| A clickable name | `await message.mention()` returns HTML |
| The id of the chat | `message.chat_id` |
| The title and type of the chat | `await message.getChat()` |
| The sender's role in a group | `await message.getChatMember()` |

A sender is not always a person. Channel posts, and messages from anonymous administrators, come from a chat. Then `message.sender_id` is a [`MessageSenderChat`][pytdbot.types.MessageSenderChat], `message.from_id` is the id of that chat, and `getUser()` returns an error.

## Replies

`message.reply_to_message_id` is the id of the message it replies to, or `None`. Get the message itself with `getRepliedMessage()`:

```python
@client.on_command("/quote")
async def quote(client: Client, message: types.Message):
    original = await message.getRepliedMessage()
    if not original:
        await message.reply_text("Reply to a message with /quote.")
        return
    await message.reply_text(f"They said: {original.text}")
```

## Act on it

```python
sent = await message.reply_text("One moment…")
await sent.edit_text("Done.")

await message.react("🔥")
await message.pin()
await message.forward(chat_id)
await message.copy(chat_id)
await message.delete()
```

- `edit_text`, `edit_photo` and the other edit methods work on messages your bot sent. Editing without `reply_markup` removes the inline keyboard.
- `react` is for bots. `react(None)` takes the reaction back. For a user account, call [`addMessageReaction`][pytdbot.functions.addMessageReaction].
- `copy` sends the same content without "Forwarded from".
- `delete` removes the message for everyone. `delete(revoke=False)` removes it only for you, in private chats and basic groups.

`await message.getMessageProperties()` tells you what is allowed right now, for example `can_be_edited` or `can_be_deleted_for_all_users`.

## Moderate a group

These act on the sender. The bot must be an administrator with the right to ban users.

```python
import time

await message.ban()
await message.ban(banned_until_date=int(time.time()) + 86400)
await message.kick()
await message.restrict(
    types.ChatPermissions(), restricted_until_date=int(time.time()) + 3600
)
```

- Dates are Unix timestamps. A ban or restriction shorter than 30 seconds or longer than 366 days lasts forever.
- `kick` removes the person, who can come back. `ban` keeps them out.
- An empty [`ChatPermissions`][pytdbot.types.ChatPermissions] allows nothing, which mutes the person. Set a field to `True` to allow it.

## Show that you are working

```python
async with message.action("upload_document"):
    path = await make_report()
    await message.reply_document(types.InputFileLocal(path=path))
```

The chat shows "sending a file" until the block ends. Pytdbot repeats the action every four seconds, because Telegram hides it after a short time. `await message.action("typing")` sends it once.

| Action | Action |
| --- | --- |
| `typing` | `upload_document` |
| `upload_photo` | `choose_sticker` |
| `record_video`, `upload_video` | `find_location` |
| `record_voice`, `upload_voice` | `record_video_note`, `upload_video_note` |

Next: [Sending messages](sending.md).
