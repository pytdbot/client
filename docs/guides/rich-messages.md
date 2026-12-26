---
description: Build messages with headings, tables, lists, media and buttons from HTML or Markdown.
---

# Rich messages

A rich message is a small document inside a chat, with headings, tables, checklists, media and buttons. Bots write them in HTML or Markdown. They can hold up to 32768 characters, eight times as many as a normal message.

```python
from pytdbot import utils

html = (
    utils.heading(2, "Jeddah to Makkah")
    + utils.table(
        utils.table_header("Stop", "Drive"),
        utils.table_row(utils.table_cell("Bahrah"), utils.table_cell("30 min")),
        utils.table_row(utils.table_cell("Makkah"), utils.table_cell("40 min")),
        striped=True,
    )
    + utils.unordered_list(
        utils.list_item("Fill the tank", checked=True),
        utils.list_item("Bring bottles for Zamzam", checked=False),
    )
)
await message.reply_rich_message(html=html)
```

Each helper returns a string of HTML, so you can join them with `+`, store them, or write the tags yourself. `client.sendRichMessage(chat_id, html=html)` sends to any chat.

!!! warning "Escape text from people"
    Layout helpers such as `paragraph` and `table_cell` insert text as it is, because it may contain other tags. Use `utils.escape_html(text)` for anything you did not write. Text helpers such as `bold` and `code` escape by default.

## Markdown

Text that is already Markdown, such as the answer of a language model, can be sent directly. Pass `markdown` or `html`, not both.

```python
await message.reply_rich_message(
    markdown="## Today\n\n- [x] Fill the tank\n- [ ] Bring bottles for Zamzam"
)
```

## Building blocks

| You want | Helper |
| --- | --- |
| Heading, level 1 to 6 | `heading(level, text)` |
| Paragraph | `paragraph(...)` |
| Lists and checklists | `unordered_list(...)`, `ordered_list(...)`, `list_item(..., checked=True)` |
| Table | `table(...)`, `table_header(...)`, `table_row(...)`, `table_cell(...)` |
| A part that opens on tap | `details(..., summary="More")` |
| Quote | `blockquote(...)`, `aside(...)` |
| Line, footer | `horizontal_rule()`, `footer(...)` |
| Highlight, small text | `marked(...)`, `subscript(...)`, `superscript(...)` |
| Formula in LaTeX | `tg_math(...)`, `tg_math_block(...)` |
| Map | `tg_map(lat, long, zoom)` |

The styles of [text formatting](formatting.md), such as `bold` and `hyperlink`, work inside them. The [reference](../reference/helpers/index.md#utils) lists every helper.

## Buttons

Buttons can sit in a line of text or fill a row.

```python
from pytdbot import utils

html = utils.paragraph(
    "Your order is ready. ",
    utils.tg_button("Track it", type="url", url="https://example.com/track"),
) + utils.tg_button_row(
    utils.tg_button(
        "Confirm",
        type="callback_data",
        data=utils.callback_data("confirm", 42),
        style="success",
    ),
    utils.tg_button("Copy code", type="copy_text", text="A1B2"),
)
await message.reply_rich_message(html=html)
```

A `callback_data` button reaches the same handler as an inline keyboard. See [answer a press](keyboards.md#answer-a-press).

| `type` | Needs |
| --- | --- |
| `url`, `web_app`, `login_url` | `url` |
| `callback_data` | `data` |
| `copy_text` | `text` |
| `switch_inline_query`, `switch_inline_query_current_chat`, `switch_inline_query_chosen_chat` | `query` |
| `disabled` | Nothing |

`style` is `"primary"`, `"danger"` or `"success"`. `"link"` makes a callback button look like a link.

## Media

A URL works directly in `image`, `video` and `audio`. For your own files, attach them with an id and use the id as the address:

```python
from pytdbot import utils

html = utils.figure(
    utils.image("tg://photo?id=fountain"),
    utils.figcaption("King Fahd's Fountain, Jeddah"),
)
await message.reply_rich_message(
    html=html,
    media=[
        types.InputRichMessageMedia(
            id="fountain",
            media=types.InputMessagePhoto(
                photo=types.InputPhoto(photo=types.InputFileLocal(path="fountain.jpg"))
            ),
        )
    ],
)
```

The id can have up to 64 letters, digits, `-` and `_`. The address begins with `tg://photo`, `tg://video`, `tg://audio` or `tg://animation`, to match the kind of file. `tg_collage` and `tg_slideshow` group several.

## Edit and read

```python
from pytdbot import utils

sent = await message.reply_rich_message(html=utils.paragraph("Loading…"))
await sent.edit_rich_message(html=utils.paragraph("Ready"))
```

When someone sends or forwards a rich message to your bot, `message.content` is a [`MessageRichMessage`][pytdbot.types.MessageRichMessage]. Turn it back into HTML, with its media ready to send again:

```python
from pytdbot import utils

if isinstance(message.content, types.MessageRichMessage):
    html, media = utils.rich_message_to_html(message.content.message)
    await message.reply_rich_message(html=html, media=media)
```

Next: [Buttons and keyboards](keyboards.md).
