---
description: Log in to your own Telegram account with a phone number or QR code and automate it with Pytdbot.
---

# User accounts

Pytdbot can log in as you instead of a bot. It then receives everything your account receives and can do what a Telegram app can do, such as read the history of a chat or join a channel.

!!! warning "Your account is at risk"
    Telegram limits or bans accounts that spam, scrape or act like bots. Read the [Terms of Service](https://telegram.org/tos), start with an account you can afford to lose, and go slowly.

## Log in

Pass `user_bot=True` and no token. TDLib then asks for what it needs, one step at a time, with `updateAuthorizationState`. Answer each step in a handler:

```python title="account.py"
import asyncio

from pytdbot import Client, types

client = Client(
    api_id=0,
    api_hash="API_HASH",
    files_directory="account",
    database_encryption_key="KEY",
    user_bot=True,
)


async def ask(question: str) -> str:
    return (await asyncio.to_thread(input, question)).strip()


@client.on_updateAuthorizationState()
async def log_in(client: Client, update: types.UpdateAuthorizationState):
    state = update.authorization_state
    while True:
        if isinstance(state, types.AuthorizationStateWaitPhoneNumber):
            result = await client.setAuthenticationPhoneNumber(
                phone_number=await ask("Phone number, like +9665…: ")
            )
        elif isinstance(state, types.AuthorizationStateWaitCode):
            result = await client.checkAuthenticationCode(code=await ask("Code: "))
        elif isinstance(state, types.AuthorizationStateWaitPassword):
            result = await client.checkAuthenticationPassword(
                password=await ask(f"Password (hint: {state.password_hint}): ")
            )
        else:
            return
        if result:
            return
        print(result.message)


@client.on_command("!ping")
async def ping(client: Client, message: types.Message):
    if message.is_outgoing:
        await message.edit_text("pong")


asyncio.run(client.run())
```

You do this once. TDLib keeps the session in `files_directory`, and the next run goes straight to `authorizationStateReady`. Anyone who has that folder and the encryption key is logged in as you, so protect both.

`input()` blocks the program, so it runs in a thread and the other handlers keep going.

## Use a QR code

Call [`requestQrCodeAuthentication`][pytdbot.functions.requestQrCodeAuthentication] instead of sending a phone number. The next state is [`AuthorizationStateWaitOtherDeviceConfirmation`][pytdbot.types.AuthorizationStateWaitOtherDeviceConfirmation], and its `link` is what you show as a QR code. The link changes regularly and each new one arrives as the same state again.

Scan it in Telegram under **Settings → Devices → Link Desktop Device**. If the account has a password, `AuthorizationStateWaitPassword` comes next. The repository has a [complete example](https://github.com/pytdbot/client/blob/main/examples/userbot.py) that draws the code in the terminal.

## What is different from a bot

- **You receive your own messages.** For a bot, Pytdbot skips outgoing messages. For your account it does not, so check `message.is_outgoing` before you react. Without that check, a handler that sends a message can trigger itself forever.
- **`start()` does not wait for the login.** For a bot it returns after the login. For an account it returns while the login is still going on. Wait for `authorizationStateReady` before you call methods.
- **Some features are only for bots.** Inline buttons, invoices and callback queries are examples. The [API reference](../reference/index.md) says "for bots only" where it applies.
- **Some features are only for accounts**, such as [`getChatHistory`][pytdbot.functions.getChatHistory], [`searchMessages`][pytdbot.functions.searchMessages] and [`joinChat`][pytdbot.functions.joinChat].

## Read a chat

```python
async def last_messages(client: Client, username: str):
    chat = await client.searchPublicChat(username=username)
    if not chat:
        return []

    messages, from_id = [], 0
    while len(messages) < 200:
        page = await client.getChatHistory(
            chat_id=chat.id, from_message_id=from_id, offset=0, limit=100
        )
        if not page or not page.messages:
            break
        messages += page.messages
        from_id = page.messages[-1].id
    return messages
```

TDLib decides how many messages each page has, and it is often fewer than `limit`. Keep asking until a page is empty.

## Log out

`client.stop()` closes TDLib and keeps the session. To end the session, call [`client.logOut()`][pytdbot.functions.logOut], or remove the device in Telegram under **Settings → Devices**.

Next: [how it works](how-it-works.md).
