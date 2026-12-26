---
description: What changes when you come from aiogram, python-telegram-bot, Pyrogram or the HTTP Bot API.
---

# Coming from the Bot API

Most libraries for bots send HTTP requests to Telegram's Bot API server. That server is itself built on TDLib. Pytdbot contains TDLib and talks to Telegram directly.

## What stays the same

- The token from [@BotFather](https://t.me/BotFather), and everything you set there.
- The ids of users, groups and channels, including the `-100` of channels.
- HTML, MarkdownV2 and inline keyboards.
- The rules of Telegram, such as limits and privacy mode.

## What is different

| Bot API | Pytdbot |
| --- | --- |
| Only a token | A token, and `api_id` and `api_hash` from [my.telegram.org](https://my.telegram.org/apps) |
| Polling or a webhook | Neither. The connection stays open. |
| Files up to {{ bot_api_download }} MB down and {{ bot_api_send }} MB up | Files up to {{ file_limit }} MB both ways |
| An error is an exception in most libraries | An error is a [returned object](errors.md) |
| `file_id` | `message.remote_file_id`. It is the same id, so the ones you stored still work. |
| `message.photo`, `message.document` | One field, [`message.content`](messages.md#what-kind-it-is) |
| Bots only | Bots and [user accounts](../getting-started/user-accounts.md) |
| Nothing on disk | A folder with the session, for [one process](../getting-started/how-it-works.md#what-is-on-disk) at a time |

If your bot uses a webhook now, delete it with the Bot API's `deleteWebhook`. Otherwise your old server keeps receiving the messages too.

## Names

| Bot API | Pytdbot |
| --- | --- |
| `sendMessage` | `sendTextMessage` or `message.reply_text` |
| `sendPhoto`, `sendDocument`, … | The same, or `message.reply_photo`, … |
| `editMessageText` | `message.edit_text` or `editTextMessage` |
| `answerCallbackQuery` | `query.answer` |
| `getChatMember` | `getChatMember` or `message.getChatMember` |
| `banChatMember` | `message.ban` or `banChatMember` |
| `sendChatAction` | `message.action` |
| `setMyCommands` | `setCommands` |
| `answerInlineQuery` | `update.answer` |

!!! warning "sendMessage exists here too"
    In TDLib, `sendMessage` is a general method that takes an `InputMessageContent`. For plain text, use `sendTextMessage`.

## Message ids

TDLib's message ids are larger. If you have stored ids from the Bot API, convert them:

```python
def to_tdlib(message_id: int) -> int:
    return message_id << 20


def to_bot_api(message_id: int) -> int:
    return message_id >> 20
```

This works for messages in private chats, groups and channels alike.

## Move without surprises

1. Stop the old bot.
2. Remove the webhook, if there is one.
3. Start the new one. People do not notice, because the bot is the same account.

Next: [AI agents](ai-agents.md).
