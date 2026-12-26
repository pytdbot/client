---
description: Short, complete answers to common tasks, from welcome messages to announcements and force join.
---

# Recipes

Each recipe is ready to use in a bot like the one in the [quickstart](../getting-started/quickstart.md).

## Ask a question and wait for the answer

Keep one future for each person, and complete it when their next message arrives.

```python
from pytdbot.exception import StopHandlers

waiting: dict[tuple[int, int], asyncio.Future] = {}


async def ask(message: types.Message, question: str, timeout: float = 60) -> str | None:
    key = (message.chat_id, message.from_id)
    waiting[key] = asyncio.get_running_loop().create_future()
    await message.reply_text(question)
    try:
        return await asyncio.wait_for(waiting[key], timeout)
    except asyncio.TimeoutError:
        return None
    finally:
        waiting.pop(key, None)


@client.on_message(position=0)
async def answers(client: Client, message: types.Message):
    future = waiting.get((message.chat_id, message.from_id))
    if future and not future.done() and message.text:
        future.set_result(message.text)
        raise StopHandlers


@client.on_command("/register")
async def register(client: Client, message: types.Message):
    name = await ask(message, "What is your name?")
    if name is None:
        await message.reply_text("You took too long. Send /register to try again.")
        return
    await message.reply_text(f"Welcome, {name}!")
```

Each open question keeps a [worker](performance.md) busy, so use `workers=None` or many workers. The answers are lost when the bot restarts. For long forms, store the current step in a database.

## Send to many people

```python
async def announce(client: Client, people: list[int], text: str) -> int:
    reached = 0
    for user_id in people:
        sent = await client.sendTextMessage(user_id, text)
        if sent.limited_seconds:
            await asyncio.sleep(sent.limited_seconds)
            sent = await client.sendTextMessage(user_id, text)
        if sent:
            reached += 1
        await asyncio.sleep(0.05)
    return reached
```

The pause keeps you under 30 messages per second. Telegram has no list of the people who started your bot, so save their ids yourself. An error usually means that the person blocked the bot.

## Welcome new members

```python
from pytdbot import utils


@client.on_message()
async def welcome(client: Client, message: types.Message):
    if not isinstance(message.content, types.MessageChatAddMembers):
        return
    for user_id in message.content.member_user_ids:
        user = await client.getUser(user_id=user_id)
        if user:
            name = utils.mention(user.first_name, user.id)
            await message.reply_text(f"Welcome, {name}!", parse_mode="html")
```

People who join with a link appear as [`MessageChatJoinByLink`][pytdbot.types.MessageChatJoinByLink] instead, and the sender is the new member. To follow everyone who joins or leaves, make the bot an administrator and use `on_updateChatMember`.

## Approve join requests

```python
@client.on_updateNewChatJoinRequest()
async def approve(client: Client, update: types.UpdateNewChatJoinRequest):
    await client.processChatJoinRequest(
        chat_id=update.chat_id, user_id=update.request.user_id, approve=True
    )
```

The bot must be an administrator who can invite people.

## Require joining a channel

```python
async def has_joined(client: Client, channel_id: int, user_id: int) -> bool:
    member = await client.getChatMember(
        chat_id=channel_id, member_id=types.MessageSenderUser(user_id=user_id)
    )
    if not member:
        return False
    return isinstance(
        member.status,
        (
            types.ChatMemberStatusCreator,
            types.ChatMemberStatusAdministrator,
            types.ChatMemberStatusMember,
        ),
    )
```

The bot must be an administrator of the channel to see its members.

## Delete a message after a while

```python
async def delete_later(message: types.Message, seconds: float):
    await asyncio.sleep(seconds)
    await message.delete()


@client.on_command("/secret")
async def secret(client: Client, message: types.Message):
    sent = await message.reply_text("This disappears in ten seconds.")
    if sent:
        await delete_later(sent, 10)
```

## Turn pages with buttons

```python
from pytdbot.utils import callback_data

PAGES = ["First page", "Second page", "Third page"]


def pager(page: int) -> types.ReplyMarkupInlineKeyboard:
    def button(text: str, target: int) -> types.InlineKeyboardButton:
        return types.InlineKeyboardButton(
            text=text,
            type=types.InlineKeyboardButtonTypeCallback(
                data=callback_data("page", target)
            ),
        )

    row = []
    if page > 0:
        row.append(button("Back", page - 1))
    if page < len(PAGES) - 1:
        row.append(button("Next", page + 1))
    return types.ReplyMarkupInlineKeyboard(rows=[row])


@client.on_command("/book")
async def book(client: Client, message: types.Message):
    await message.reply_text(PAGES[0], reply_markup=pager(0))


@client.on_updateNewCallbackQuery()
async def turn(client: Client, query: types.UpdateNewCallbackQuery):
    if query.callback_data.action == "page":
        page = query.callback_data.data
        await query.edit_message_text(PAGES[page], reply_markup=pager(page))
        await query.answer("")
```

## Limit how often someone can write

```python
import time

from pytdbot.exception import StopHandlers

last_seen: dict[int, float] = {}


@client.on_message(position=0)
async def slow_down(client: Client, message: types.Message):
    now = time.monotonic()
    if now - last_seen.get(message.from_id, 0) < 1:
        raise StopHandlers
    last_seen[message.from_id] = now
```

## Run something every hour

```python
async def every_hour(client: Client):
    while True:
        await client.sendTextMessage(chat_id, "One more hour has passed.")
        await asyncio.sleep(3600)


async def main():
    async with client:
        task = asyncio.create_task(every_hour(client))
        await client.idle()
        task.cancel()


asyncio.run(main())
```

Next: [Coming from the Bot API](bot-api.md).
