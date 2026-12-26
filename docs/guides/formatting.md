---
description: Format text with HTML or Markdown, escape text from people, and use the helpers in pytdbot.utils.
---

# Text formatting

Text is sent as it is, unless you say how to read it. HTML is the easiest to get right:

```python
await message.reply_text("<b>Bold</b> and <code>code</code>", parse_mode="html")
```

Set it once for the whole client and leave `parse_mode` out:

```python
client = Client(
    token="TOKEN",
    api_id=0,
    api_hash="API_HASH",
    files_directory="bot",
    database_encryption_key="KEY",
    default_parse_mode="html",
)
```

`parse_mode` also applies to captions.

## Tags

| Looks like | HTML | `"markdownv2"` | Helper |
| --- | --- | --- | --- |
| **Bold** | `<b>text</b>` | `*text*` | `bold` |
| *Italic* | `<i>text</i>` | `_text_` | `italic` |
| Underline | `<u>text</u>` | `__text__` | `underline` |
| ~~Strikethrough~~ | `<s>text</s>` | `~text~` | `strikethrough` |
| Spoiler | `<tg-spoiler>text</tg-spoiler>` | `||text||` | `spoiler` |
| `Code` | `<code>text</code>` | `` `text` `` | `code` |
| Code block | `<pre>text</pre>` | ` ```text``` ` | `pre`, `pre_code` |
| Link | `<a href="URL">text</a>` | `[text](URL)` | `hyperlink` |
| Mention | `<a href="tg://user?id=1">text</a>` | `[text](tg://user?id=1)` | `mention` |
| Quote | `<blockquote>text</blockquote>` | `>text` | `quote` |

`"markdown"` is Telegram's older mode with fewer styles. Prefer the other two for new code.

## Text from people

A name such as `<3 Sara` breaks HTML, and Telegram refuses the message. Escape everything you did not write yourself:

```python
from pytdbot import utils

name = utils.escape_html("<3 Sara")
await message.reply_text(f"Hello <b>{name}</b>", parse_mode="html")
```

The helpers escape for you:

```python
from pytdbot import utils

text = f"{utils.bold('<3 Sara')} sent {utils.hyperlink('a link', 'https://example.com')}"
await message.reply_text(text, parse_mode="html")
```

Pass `escape=False` when the text is already formatted, for example to put italic inside bold. Pass `html=False` to get MarkdownV2 instead, and `utils.escape_markdown` to escape for it.

## Mention people

```python
from pytdbot import utils

await message.reply_text(f"Hi {await message.mention()}", parse_mode="html")
await message.reply_text(utils.mention("Sara", 1234567), parse_mode="html")
```

A mention works by id, so it also works for people without a username.

## Read formatted text

`message.text` has no formatting. These return it as HTML:

```python
from pytdbot import utils

utils.message_to_html(message)
```

For any other [`FormattedText`][pytdbot.types.FormattedText], such as a poll question, use `utils.get_formatted_text`.

To work with the parts yourself, read `message.entities`. Offsets count UTF-16 units, as everywhere in Telegram. An emoji often takes two of them, so slicing a Python string with these numbers can be wrong. The helpers above handle it.

## Parse without sending

```python
parsed = await client.parseText("<b>Total</b>: 40", parse_mode="html")
if not parsed:
    print(parsed.message)
```

The result is a `FormattedText`. TDLib's own methods and types take one wherever they show text.

## Limits

| Text | Longest |
| --- | --- |
| Message | 4096 characters |
| Caption | 1024 characters |
| [Rich message](rich-messages.md) | 32768 characters |

These are the usual limits, counted after the tags are removed. Telegram can change them, and the current values are in `client.options`:

```python
limit = client.options["message_text_length_max"]
```

Next: [Media and files](media.md).
