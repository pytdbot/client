---
description: Answer bot commands, read their arguments and deep links, handle groups, and set the command menu.
---

# Commands

```python
@client.on_command("/start", "/help")
async def start(client: Client, message: types.Message):
    await message.reply_text("Send me a link and I will shorten it.")
```

The text of the message must be exactly one of the commands. Pytdbot does not add a slash or ignore case, so `"/start"` answers `/start` and nothing else. This also means you can use any prefix you like, such as `"!ping"` for a user account.

`on_command` finds the handler with one dictionary lookup. A bot with a hundred commands routes a message as fast as a bot with one.

## Arguments

With `prefix=True` the message only has to begin with the command.

```python
import random


@client.on_command("/roll", prefix=True)
async def roll(client: Client, message: types.Message):
    command, _, sides = message.text.partition(" ")
    if command != "/roll":
        return
    if not sides.isdigit() or int(sides) < 2:
        await message.reply_text("Usage: /roll 20")
        return
    await message.reply_text(str(random.randint(1, int(sides))))
```

- `"/roll"` with `prefix=True` also matches `/rollback`, because that begins with the same letters. The check of `command` handles it.
- An exact command always wins over a prefix.
- When several prefixes match, only the one you registered first runs.

## Deep links

`https://t.me/your_bot?start=ref_42` opens the bot, and the person sends `/start ref_42`. That is not exactly `/start`, so read it with a prefix:

```python
@client.on_command("/start", prefix=True)
async def start(client: Client, message: types.Message):
    code = message.text.removeprefix("/start").strip()
    await message.reply_text(f"Invited by {code}" if code else "Welcome!")
```

## Groups

In a group, people often pick a command from the menu, and Telegram writes it as `/start@your_bot`. Register that form too. The username is known after login, so add it there:

```python
async def rules(client: Client, message: types.Message):
    await message.reply_text("Be kind.")


async def main():
    async with client:
        username = client.me.usernames.editable_username
        client.add_command(rules, "/rules", f"/rules@{username}")
        await client.idle()


asyncio.run(main())
```

Bots do not see every message of a group by default. In privacy mode they receive commands meant for them and replies to them. Change it with `/setprivacy` in [@BotFather](https://t.me/BotFather), then add the bot to the group again.

## Commands and other handlers

A command is still a message, so `on_message()` handlers see it too. To keep them from running, raise `StopHandlers` in the command:

```python
from pytdbot.exception import StopHandlers


@client.on_command("/cancel", position=0)
async def cancel(client: Client, message: types.Message):
    await message.reply_text("Cancelled.")
    raise StopHandlers
```

All commands share one place among the message handlers. It is the smallest `position` that any command has, or the place of the first command when none has one.

## The command menu

Telegram shows a list of commands next to the text field. Set it once, for example when the bot starts:

```python
await client.setCommands(
    commands=[
        types.BotCommand(command="start", description="Start over"),
        types.BotCommand(command="roll", description="Roll a die"),
    ]
)
```

Here the names have no slash. `scope` limits the list to some chats, such as [`BotCommandScopeAllGroupChats`][pytdbot.types.BotCommandScopeAllGroupChats], and `language_code` to people who use a language.

Next: [Filters](filters.md).
