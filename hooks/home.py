"""Fill the home page, and the values that change with a release in every page."""

import html
import json
import re
import runpy
from datetime import date
from importlib.metadata import metadata
from pathlib import Path

from properdocs.exceptions import PluginError
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import PythonLexer

from pytdbot import VERSION
from pytdbot.ai.lookup import get_lookup

SNIPPETS = Path("docs/snippets")
PYTHONS = sorted(
    re.findall(
        r"Python :: (3\.\d+)", "\n".join(metadata("pytdbot").get_all("Classifier"))
    ),
    key=lambda version: int(version[2:]),
)
# In MB. Telegram's limits, from https://core.telegram.org/bots/api
FILE_LIMIT, BOT_API_SEND, BOT_API_DOWNLOAD = 2000, 50, 20
FILES = (
    ("Photo", "corniche.jpg", 4),
    ("Song", "song.mp3", 9),
    ("Clip", "al-balad.mp4", 45),
    ("Lecture", "lecture.mp4", 515),
    ("Film", "film.mkv", FILE_LIMIT),
)
PRERELEASE = re.search("[a-z]", VERSION) is not None
PIP = "pip install --pre" if PRERELEASE else "pip install"
INSTALL = f'{PIP} "pytdbot[tdjson]"'
LANDING = 'pip install --upgrade "pytdbot[tdjson]"'
TYPED = "sendMess"
BOARD = (
    (("A bot that answers commands", "getting-started/quickstart/"),),
    (
        ("Buttons and menus", "guides/keyboards/"),
        ("Inline mode", "guides/inline-mode/"),
    ),
    (
        ("Photos and files", "guides/media/"),
        ("Albums", "guides/media/#albums"),
        ("Rich messages", "guides/rich-messages/"),
    ),
    (
        ("Payments in Stars", "guides/payments/"),
        ("A Mini App", "guides/mini-apps/"),
    ),
    (("Something for my own account", "getting-started/user-accounts/"),),
    (
        ("Many bots in one process", "guides/multiple-clients/"),
        ("Bots on many machines", "guides/tdlib-server/"),
    ),
    (("I have a Bot API bot already", "guides/bot-api/"),),
)


def install():
    return (
        '<div class="install highlight no-copy"><pre><code>'
        f'<span class="prompt" aria-hidden="true">$ </span>{html.escape(LANDING, False)}'
        '</code></pre><button type="button" class="install-copy" '
        f'data-copy="{html.escape(LANDING)}">Copy</button></div>'
    )


def code_lines(source, first, last):
    """Each line on its own, so the page can point at the lines that run."""
    marked = highlight(source, PythonLexer(), HtmlFormatter(nowrap=True))
    lines = marked.splitlines()[first - 1 : last]
    while lines and not lines[-1].strip():
        lines.pop()
    return "".join(
        f'<span class="ln" data-n="{first + index}">{line or " "}\n</span>'
        for index, line in enumerate(lines)
    )


def stage():
    scenes = runpy.run_path(str(SNIPPETS / "record.py"))["record_all"]()
    tabs, panels = [], []
    for index, (name, scene) in enumerate(scenes.items()):
        source = (SNIPPETS / f"{name}.py").read_text(encoding="utf-8")
        selected = index == 0
        tabs.append(
            f'<button type="button" role="tab" id="stage-tab-{name}" data-name="{name}"'
            f' aria-controls="stage-{name}" aria-selected="{str(selected).lower()}"'
            f"{'' if selected else ' tabindex=-1'}>{html.escape(scene['title'])}</button>"
        )
        code = code_lines(source, *scene["code"])
        panels.append(
            f'<div role="tabpanel" id="stage-{name}" class="code highlight no-copy"'
            f' aria-labelledby="stage-tab-{name}" tabindex="0"{"" if selected else " hidden"}>'
            f"<pre><code>{code}</code></pre></div>"
        )
    data = json.dumps(scenes, ensure_ascii=False, separators=(",", ":"))
    data = data.replace("</", "<\\/")
    return (
        '<section class="stage" data-tabs aria-label="Bots written with Pytdbot">'
        f'<div class="stage-tabs" role="tablist" aria-label="Examples">{"".join(tabs)}</div>'
        f'<div class="stage-code">{"".join(panels)}</div>'
        '<div class="chat"><div class="chat-top"><span class="face" aria-hidden="true"></span>'
        '<p><b class="chat-name"></b><span class="chat-state"></span></p>'
        '<button type="button" class="replay">Replay</button></div>'
        '<div class="chat-log" role="log" aria-label="Chat with the bot" tabindex="0"></div>'
        '<div class="chat-bar" aria-hidden="true"><span class="draft"></span>'
        '<svg viewBox="0 0 20 20"><path class="fill" d="M2.6 17.6 18.4 10 2.6 2.4l1.5 6L12 10l-7.9 1.6z"/></svg></div></div>'
        '<p class="stage-note">These are recorded runs of the real library, line by line. '
        "The buttons work, press them.</p>"
        f'<script type="application/json" class="scenes">{data}</script>'
        "</section>"
    )


def send():
    """One file, sent through both. This is how it looks once both have finished."""
    _, name, size = FILES[3]
    options = "".join(
        f'<label><input type="radio" name="file" value="{megabytes}" data-name="{file}"'
        f"{' checked' if file == name else ''}><span>{label}</span></label>"
        for label, file, megabytes in FILES
    )
    ways = "".join(
        f'<div class="way {"sent" if size <= limit else "failed"}" data-limit="{limit}" role="status" aria-atomic="true">'
        f"<p class='way-top'><b>{title}</b> <span>up to {limit} MB</span></p>"
        '<div class="way-chat"><div class="bubble document">'
        '<svg viewBox="0 0 42 42" aria-hidden="true"><circle cx="21" cy="21" r="21"/>'
        '<circle class="ring" cx="21" cy="21" r="17" pathLength="1"/>'
        '<path class="tick" d="m14 21.5 5 5 9.5-10.5"/><path class="cross" d="m15 15 12 12m0-12L15 27"/></svg>'
        f"<div><b>{name}</b><small>{size} MB</small></div></div>"
        f'<p class="way-result">{"Sent" if size <= limit else "Too large, not sent"}</p></div></div>'
        for title, limit in (("Bot API", BOT_API_SEND), ("Pytdbot", FILE_LIMIT))
    )
    return (
        f'<div class="send"><fieldset><legend>Send a file</legend>{options}</fieldset>'
        f'<div class="ways">{ways}</div></div>'
    )


def api():
    functions = get_lookup().td_api["functions"]
    items = []
    for index, name in enumerate(n for n in functions if n.startswith(TYPED)):
        items.append(
            f'<li{" class=on" if not index else ""}><a href="reference/functions/{name}/">{name}</a></li>'
        )
    return (
        '<div class="editor"><label class="editor-line"><span class="k">await</span> client.'
        f'<input type="text" value="{TYPED}" spellcheck="false" autocomplete="off" autocapitalize="off" '
        'aria-label="Type the name of a TDLib method" size="24"></label>'
        f'<ul class="complete" aria-label="Matching methods">{"".join(items)}</ul>'
        '<div class="complete-doc" role="status"></div></div>'
    )


def counts():
    stats = get_lookup().stats()
    return (
        f"<p>{stats['functions']:,} methods, {stats['types']:,} types and {stats['updates']:,} updates "
        f"of TDLib {html.escape(str(stats['tdlib_version']))}, and {stats['helpers']:,} shortcuts on top, "
        "such as <code>message.reply_text()</code>. Type a name to try it.</p>"
    )


def board():
    rows = "".join(
        '<div class="row">'
        + "".join(f'<a href="{url}">{html.escape(text)}</a>' for text, url in row)
        + "</div>"
        for row in BOARD
    )
    return (
        '<svg class="bot-small" viewBox="0 0 136 172" aria-hidden="true"><path d="M0 68a68 68 0 1 1 68 68c-22 0-33 9-34 30v6H0Z"/>'
        '<g class="eyes"><rect x="44.5" y="49" width="15" height="34" rx="7.5"/><rect x="84.5" y="49" width="15" height="34" rx="7.5"/></g></svg>'
        f'<div class="board-message"><h2>What are you building?</h2><nav aria-label="Guides">{rows}</nav></div>'
    )


PARTS = {
    "install": install,
    "stage": stage,
    "send": send,
    "api": api,
    "counts": counts,
    "board": board,
}


def on_page_content(content, page, config, files):
    """The parts are added after Markdown ran, it would change their HTML."""

    def fill(match):
        name = match.group(1)
        if name not in PARTS:
            raise PluginError(f"{page.file.src_uri} asks for an unknown part: {name}")
        return PARTS[name]()

    return re.sub(r"<!-- home:([\w-]+) -->", fill, content)


def on_config(config):
    config.copyright = f"© 2022–{date.today().year} {config.site_name}"
    return config


def on_page_markdown(markdown, page, config, files):
    stats = get_lookup().stats()
    values = {
        "install": INSTALL,
        "pip": PIP,
        "methods": f"{stats['functions']:,}",
        "updates": f"{stats['updates']:,}",
        "tdlib": stats["tdlib_version"],
        "python": PYTHONS[0],
        "python_latest": PYTHONS[-1],
        "file_limit": str(FILE_LIMIT),
        "bot_api_send": str(BOT_API_SEND),
        "bot_api_download": str(BOT_API_DOWNLOAD),
        "file_times": str(FILE_LIMIT // BOT_API_SEND),
    }

    def fill(match):
        name = match.group(1)
        if name not in values:
            raise PluginError(f"{page.file.src_uri} asks for an unknown value: {name}")
        return values[name]

    return re.sub(r"\{\{ (\w+) \}\}", fill, markdown)
