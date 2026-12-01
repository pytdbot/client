# Bound methods

Types carry shortcuts so you do not rebuild TDLib requests by hand.

| On | Examples |
| --- | --- |
| [`Message`][pytdbot.types.Message] | [`text`][pytdbot.Message.text], [`caption`][pytdbot.Message.caption], [`from_id`][pytdbot.Message.from_id], [`reply_text`][pytdbot.Message.reply_text], [`reply_photo`][pytdbot.Message.reply_photo], [`edit_text`][pytdbot.Message.edit_text], [`edit_photo`][pytdbot.Message.edit_photo], [`action`][pytdbot.Message.action], [`mention`][pytdbot.Message.mention] |
| [`File`][pytdbot.types.File] | [`download`][pytdbot.File.download], [`delete`][pytdbot.File.delete] |
| [`UpdateNewCallbackQuery`][pytdbot.types.UpdateNewCallbackQuery] | [`answer`][pytdbot.UpdateNewCallbackQuery.answer], [`reply_text`][pytdbot.UpdateNewCallbackQuery.reply_text], [`edit_message_text`][pytdbot.UpdateNewCallbackQuery.edit_message_text], [`edit_message_photo`][pytdbot.UpdateNewCallbackQuery.edit_message_photo] |
| [`UpdateNewInlineCallbackQuery`][pytdbot.types.UpdateNewInlineCallbackQuery] | The `answer`, `reply_*`, `text` and `edit_message_*` methods above; `getMessage` returns `None` |
| [`UpdateNewGuestQuery`][pytdbot.types.UpdateNewGuestQuery] | [`answer`][pytdbot.UpdateNewGuestQuery.answer], [`answer_text`][pytdbot.UpdateNewGuestQuery.answer_text], [`answer_photo`][pytdbot.UpdateNewGuestQuery.answer_photo] |
| [`InlineMessageId`][pytdbot.types.InlineMessageId] | [`edit_text`][pytdbot.InlineMessageId.edit_text], [`edit_caption`][pytdbot.InlineMessageId.edit_caption], [`edit_reply_markup`][pytdbot.InlineMessageId.edit_reply_markup] |
| [`UpdateNewInlineQuery`][pytdbot.types.UpdateNewInlineQuery] | [`answer`][pytdbot.UpdateNewInlineQuery.answer] |

```python
@client.on_message()
async def echo(c: Client, message: types.Message):
    if isinstance(message.content, types.MessageText):
        await message.reply_text(message.text, entities=message.entities)
    elif isinstance(message.content, types.MessagePhoto):
        await message.reply_photo(message.remote_file_id, caption=message.caption)
```

[`remote_file_id`][pytdbot.Message.remote_file_id] is a `str` remote id ([`InputFileRemote`][pytdbot.types.InputFileRemote]). A local file is [`InputFileLocal`][pytdbot.types.InputFileLocal] with `path=`. See [Sending](sending.md).

## Guest queries

A guest query is the bot being mentioned by username from a chat it isn't a member of. It is answered with a single inline result, and the answer returns an [`InlineMessageId`][pytdbot.types.InlineMessageId], which can edit that message. Media results are referenced by URL and their content carries only the caption; [`answer_sticker`][pytdbot.UpdateNewGuestQuery.answer_sticker] takes a sticker file identifier, not a link.

```python
@client.on_updateNewGuestQuery()
async def on_guest(c: Client, query: types.UpdateNewGuestQuery):
    sent = await query.answer_text("Hello", title="Greeting")
    await query.answer_photo("https://example.com/photo.jpg", caption="Look", thumbnail_url="https://example.com/thumb.jpg")
    await sent.edit_text("Hello again")
```

Full list: [helper reference](../reference/helpers/index.md).
