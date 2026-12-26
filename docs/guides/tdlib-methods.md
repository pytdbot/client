---
description: Call any of TDLib's methods, build its objects, find what you need, and read results.
---

# Any TDLib method

Pytdbot has every method of TDLib {{ tdlib }}: {{ methods }} of them. Each is a coroutine of the client with the same name as in TDLib.

```python
link = await client.createChatInviteLink(
    chat_id=chat_id, name="Friends", member_limit=10
)
if link:
    print(link.invite_link)
```

Arguments are always given by name.

## Objects

TDLib's types are classes in `pytdbot.types`. Their fields are given by name too:

```python
await client.setChatPermissions(
    chat_id=chat_id,
    permissions=types.ChatPermissions(can_send_basic_messages=True, can_send_photos=True),
)
```

Where TDLib expects one of several types, such as [`InputMessageContent`][pytdbot.classes.InputMessageContent], its reference page lists the types you can use.

To see what an object contains, print it. The output is JSON.

```python
print(message)
print(message.to_dict())
```

## Find a method

- Search this site. The shortcut is <kbd>/</kbd>.
- Read a page such as [`sendMessage`][pytdbot.functions.sendMessage]. It shows the arguments, the result, and what takes or returns the same type.
- Ask in the terminal, without a browser:

```bash
pytdbot-docs search "invite link"
pytdbot-docs function createChatInviteLink
```

Some methods are only for bots or only for user accounts. The description says so. If you call one with the wrong kind of account, you get an error with code 400.

## Chats and messages must be known

TDLib works with chats and messages it has seen. When it answers "Chat not found" or "Message not found", Pytdbot loads it and tries once more. If that fails too, you get the error.

## Call by name

When the name is only known while the program runs:

```python
me = await client.call_method("getMe")
version = await client.invoke({"@type": "getOption", "name": "version"})
```

`invoke` takes the request as TDLib's JSON. A request that TDLib cannot read raises `ValueError`.

Next: [Client](client.md).
