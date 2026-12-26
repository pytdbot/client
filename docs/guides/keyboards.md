---
description: Add inline buttons, answer presses, show a reply keyboard, and ask for contacts, users or chats.
---

# Buttons and keyboards

Telegram has two kinds. An **inline keyboard** is attached to a message. A **reply keyboard** replaces the person's own keyboard, and its buttons send messages.

## Inline keyboard

```python
from pytdbot.utils import callback_data

keyboard = types.ReplyMarkupInlineKeyboard(
    rows=[
        [
            types.InlineKeyboardButton(
                text="Coffee",
                type=types.InlineKeyboardButtonTypeCallback(
                    data=callback_data("drink", "coffee")
                ),
            ),
            types.InlineKeyboardButton(
                text="Tea",
                type=types.InlineKeyboardButtonTypeCallback(
                    data=callback_data("drink", "tea")
                ),
            ),
        ],
        [
            types.InlineKeyboardButton(
                text="Our menu",
                type=types.InlineKeyboardButtonTypeUrl(url="https://example.com"),
            )
        ],
    ]
)
await message.reply_text("What are you having?", reply_markup=keyboard)
```

`rows` is a list of rows, and each row is a list of buttons.

## Answer a press

`callback_data(action, data)` packs a name and a value into the button. When it is pressed, they come back in `query.callback_data`.

```python
@client.on_updateNewCallbackQuery()
async def pressed(client: Client, query: types.UpdateNewCallbackQuery):
    choice = query.callback_data
    if choice.action == "drink":
        await query.edit_message_text(f"One {choice.data}, coming up.")
        await query.answer("Order placed")
```

- Always call `query.answer`. Until then, the button shows that it is loading. `query.answer("")` answers without showing anything.
- `query.answer(text, show_alert=True)` shows a window that the person has to close.
- `data` can be anything that fits in JSON, such as a number, a list or a dictionary. The whole button has room for 64 bytes. If it is longer, `callback_data` raises `ValueError`. Store large data yourself and put its id in the button.
- If a button was not made with `callback_data`, `action` is `""`. The raw text is in `query.text`.

!!! warning "Check who pressed"
    In a group, everyone can press the button. Compare `query.sender_user_id` with the person it is for, and check permissions again for actions such as a ban.

## Answer only the person who pressed

In a group, `query.reply_text` sends a message that only this person sees. The other `reply_…` methods do the same for media.

```python
@client.on_updateNewCallbackQuery()
async def balance(client: Client, query: types.UpdateNewCallbackQuery):
    if query.callback_data.action == "balance":
        await query.reply_text("You have 40 points.")
        await query.answer("")
```

## Kinds of buttons

| `type` | What it does |
| --- | --- |
| `InlineKeyboardButtonTypeCallback(data=…)` | Tells your bot. |
| `InlineKeyboardButtonTypeUrl(url=…)` | Opens a link. |
| `InlineKeyboardButtonTypeCopyText(text=…)` | Copies text. |
| `InlineKeyboardButtonTypeUser(user_id=…)` | Opens a person's profile. |
| `InlineKeyboardButtonTypeWebApp(url=…)` | Opens a [Mini App](mini-apps.md). |
| `InlineKeyboardButtonTypeSwitchInline(query=…, target_chat=…)` | Starts your bot's [inline mode](inline-mode.md) in a chat. |
| `InlineKeyboardButtonTypeBuy()` | Pays an [invoice](payments.md). |
| `InlineKeyboardButtonTypeLoginUrl(url=…)` | Signs the person in to your website. |

A button can have a colour with `style`: [`ButtonStylePrimary()`][pytdbot.types.ButtonStylePrimary], [`ButtonStyleSuccess()`][pytdbot.types.ButtonStyleSuccess] or [`ButtonStyleDanger()`][pytdbot.types.ButtonStyleDanger].

## Reply keyboard

The text of the button arrives as a normal message.

```python
@client.on_command("/start")
async def start(client: Client, message: types.Message):
    keyboard = types.ReplyMarkupShowKeyboard(
        rows=[
            [
                types.KeyboardButton(text="Balance", type=types.KeyboardButtonTypeText()),
                types.KeyboardButton(text="Help", type=types.KeyboardButtonTypeText()),
            ]
        ],
        resize_keyboard=True,
        input_field_placeholder="Choose one",
    )
    await message.reply_text("How can I help?", reply_markup=keyboard)


@client.on_command("Balance")
async def balance(client: Client, message: types.Message):
    await message.reply_text("You have 40 points.")
```

`resize_keyboard` makes it as small as its buttons. `one_time` hides it after a press. To remove it, send a message with `types.ReplyMarkupRemoveKeyboard()`.

To make the next message a reply to yours, send `types.ReplyMarkupForceReply(input_field_placeholder="Your name")`.

## Ask for a contact, a user or a chat

These buttons work in private chats.

```python
@client.on_command("/share")
async def share(client: Client, message: types.Message):
    keyboard = types.ReplyMarkupShowKeyboard(
        rows=[
            [
                types.KeyboardButton(
                    text="Share my number",
                    type=types.KeyboardButtonTypeRequestPhoneNumber(),
                ),
                types.KeyboardButton(
                    text="Choose friends",
                    type=types.KeyboardButtonTypeRequestUsers(
                        id=1, max_quantity=3, request_name=True
                    ),
                ),
            ]
        ],
        resize_keyboard=True,
        one_time=True,
    )
    await message.reply_text("Who is coming?", reply_markup=keyboard)


@client.on_message()
async def shared(client: Client, message: types.Message):
    match message.content:
        case types.MessageContact(contact=contact):
            if contact.user_id == message.from_id:
                await message.reply_text("Got your number.")
        case types.MessageUsersShared(users=users, button_id=1):
            names = ", ".join(user.first_name for user in users)
            await message.reply_text(f"Invited: {names}")
```

People can also send the contact of someone else. That is why the example compares `contact.user_id` with the sender.

`KeyboardButtonTypeRequestChat` asks for a group or channel in the same way and arrives as [`MessageChatShared`][pytdbot.types.MessageChatShared]. `KeyboardButtonTypeRequestLocation` asks for the location.

Next: [Inline mode](inline-mode.md).
