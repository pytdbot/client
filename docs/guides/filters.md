---
description: Write filters that decide whether a handler runs, combine them, and share them between handlers.
---

# Filters

A filter is a function that receives the client and the event and returns true or false. The handler runs only when it is true.

```python
from pytdbot import filters

private = filters.create(lambda client, message: message.chat_id > 0)


@client.on_message(private)
async def in_private(client: Client, message: types.Message):
    await message.reply_text("Just the two of us.")
```

Pytdbot has no ready filters. You write the condition with the same objects your handlers use, so there is nothing extra to learn.

## Useful filters

```python
from pytdbot import filters

group = filters.create(lambda client, message: message.chat_id < 0)
reply = filters.create(lambda client, message: message.reply_to_message_id is not None)


def content(*kinds):
    return filters.create(lambda client, message: isinstance(message.content, kinds))


photo = content(types.MessagePhoto)
media = content(types.MessagePhoto, types.MessageVideo, types.MessageAnimation)


@client.on_message(photo)
async def on_photo(client: Client, message: types.Message):
    await message.reply_text("Nice photo.")
```

Chats with people have a positive id. Groups and channels have a negative one.

## With a request

A filter can be `async`. It runs before the handler, so keep it quick.

```python
from pytdbot import filters


@filters.create
async def is_admin(client: Client, message: types.Message) -> bool:
    if message.chat_id > 0:
        return False
    member = await message.getChatMember()
    return bool(member) and isinstance(
        member.status, (types.ChatMemberStatusCreator, types.ChatMemberStatusAdministrator)
    )


@client.on_command("/pin", filters=is_admin)
async def pin(client: Client, message: types.Message):
    original = await message.getRepliedMessage()
    if original:
        await original.pin()
```

If a filter raises an exception, it is logged and the handler does not run.

## Combine them

A filter keeps its function in `func`. A few lines give you "all of these":

```python
from inspect import isawaitable

from pytdbot import filters


def all_of(*wanted: filters.Filter) -> filters.Filter:
    async def check(client, event):
        for one in wanted:
            result = one.func(client, event)
            if isawaitable(result):
                result = await result
            if not result:
                return False
        return True

    return filters.create(check)
```

## What the filter receives

It receives what the handler receives. For `on_message` and `on_command` that is the message. For `on_updateNewCallbackQuery` it is the query:

```python
from pytdbot import filters


def pressed(action: str) -> filters.Filter:
    return filters.create(lambda client, query: query.callback_data.action == action)


@client.on_updateNewCallbackQuery(pressed("delete"))
async def delete(client: Client, query: types.UpdateNewCallbackQuery):
    await query.answer("Deleted")
```

Next: [Messages](messages.md).
