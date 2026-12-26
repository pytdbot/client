"""Write the API reference: a page for every method, type, update and shortcut.

The pages only exist in the built site. TDLib's own come from the lookup that
``python -m pytdbot.docs`` uses, the rest from the docstrings of the library.
"""

from __future__ import annotations

import html
import inspect
import json
import re
import textwrap
from collections import defaultdict

import mkdocs_gen_files

import pytdbot
from pytdbot import ClientManager, exception, types
from pytdbot.ai.lookup import get_lookup

FOLDERS = {
    "shortcut": "helpers",
    "method": "functions",
    "type": "types",
    "update": "updates",
    "class": "classes",
}
PYTHON_TYPES = {
    "int32": "int",
    "int53": "int",
    "int64": "int",
    "double": "float",
    "string": "str",
    "bytes": "bytes",
    "Bool": "bool",
}
# What a handler usually calls the object that has the shortcut
OWNERS = {
    "Client": "client",
    "Message": "message",
    "InlineMessageId": "inline_message",
    "MessageSender": "sender",
    "ChatActions": "action",
    "File": "file",
    "utils": "utils",
}
# Python names that have a section instead of a page
SECTIONS = {
    "Client": "client/",
    "Filter": "other/#filters",
    "create": "other/#filters",
    "Plugins": "other/#plugins",
    "ClientManager": "other/#pytdbot.ClientManager",
}
ROLE = re.compile(r":(?:py:)?(?:class|meth|func|obj|attr|exc|data|mod|ref):`~?([^`]+)`")
CODE = re.compile(r"`{2,3}([^`]+)`{2,3}|`([^`]+)`")
MARKDOWN_LINK = re.compile(r"\[([^\]]+)\]\((https?://[^)\s]+)\)")
BARE_LINK = re.compile(r"https?://[^\s<>\"]*[^\s<>\".,;:)]")
NAME = re.compile(
    r"(?<![\w/@.#&;-])(?:[a-zA-Z]+(?:_[a-z0-9]+)+|[a-z]+[A-Z]\w+)\b(?![/@])"
)
VECTOR = re.compile(r"^vector<(.+)>$")
DEFAULT = re.compile(r"[;.]?\s*Default(?:s to| is) ``[^`]*``(?: \([^)]*\))?\.?(?=\s|$)")
SHOWN = 40

COMMON = {
    "parse_mode": "How to read the formatting in the text: ``markdown``, ``markdownv2`` or ``html``. The ``default_parse_mode`` of the client is used when it is missing",
    "caption_entities": "The formatting of the caption as a list of ``TextEntity``, instead of ``parse_mode``",
    "entities": "The formatting of the text as a list of ``TextEntity``, instead of ``parse_mode``",
    "quote": "The part of the message to quote",
    "no_reply": "Send to the same chat without replying to the message",
    "ephemeral": "Send a message that only one user can see",
    "receiver_user_id": "The user who can see the ephemeral message",
    "topic_id": "The topic to send to. By default it is the topic of the message",
    "reply_markup": "Buttons or a keyboard for the message",
}

EXCEPTIONS = {
    "StopHandlers": "Raise it in a handler to skip the handlers that are left. Finalizers still run",
    "AuthorizationError": "The login was rejected, for example because the token is wrong. ``client.start()`` raises it, and ``code`` holds the error code",
    "WebAppDataError": "The parent of the three below. Catch it to refuse all data that Telegram did not sign",
    "WebAppDataInvalid": "The data of the Mini App is malformed",
    "WebAppDataOutdated": "The data is older than ``max_data_age``",
    "WebAppDataMismatch": "The signature is wrong: the data was changed, or it belongs to another bot",
}

CLIENT_ATTRIBUTES = (
    ("me", "User | None", "The bot or the account itself, once it is logged in"),
    (
        "options",
        "dict",
        'The options that TDLib reported, such as ``options["my_id"]``',
    ),
    (
        "authorization_state",
        "str | None",
        "The last login state, such as ``authorizationStateReady``",
    ),
    (
        "connection_state",
        "str | None",
        "The last connection state, such as ``connectionStateReady``",
    ),
    ("is_running", "bool | None", "Whether the client is started"),
    ("is_authenticated", "bool", "Whether the client is logged in"),
    (
        "queue",
        "asyncio.Queue",
        "The updates that wait for a worker. ``queue.qsize()`` tells how far the bot is behind",
    ),
    ("client_manager", "ClientManager | None", "The manager that runs this client"),
    ("logger", "logging.Logger", "The logger of this client"),
)

OVERVIEW = """Every method, type and update of TDLib as Pytdbot has them, and the shortcuts on top. Press <kbd>/</kbd> on any page and type a name to go straight to it.

| Section | What it has | Entries |
| --- | --- | --- |
| [Client](client.md) | Options, starting and stopping, handlers | |
| [Shortcuts](helpers/index.md) | `message.reply_text()`, `client.sendPhoto()`, `utils.bold()` | {helpers:,} |
| [Methods](functions/index.md) | What you can ask of Telegram, such as `client.getChatHistory()` | {methods:,} |
| [Types](types/index.md) | What methods take and return, such as `types.Message` | {types:,} |
| [Updates](updates/index.md) | What Telegram tells you, such as `UpdateNewMessage` | {updates:,} |
| [Classes](classes/index.md) | Groups of types, such as `MessageContent` | {classes:,} |
| [Other classes](other.md) | `ClientManager`, `Plugins`, filters and exceptions | |

This release is made for TDLib {version}.

## How to read it

TDLib describes itself in a schema, and Pytdbot turns that schema into Python. The same few rules hold everywhere:

- Methods and types take keyword arguments only, as in `types.InputFileLocal(path="cat.jpg")`.
- A type that the schema calls `message` is the class `types.Message`.
- Where a class such as `MessageContent` is expected, pass one of its types. Where you receive one, find out which with `isinstance()`.
- A field that ends in `| None` can be missing. Check it before you use it.
- A method returns [`Error`][pytdbot.types.Error] when a request fails. It does not raise.

## In the terminal

The same reference comes with the package and works offline:

```bash
python -m pytdbot.docs search "forum topic"
python -m pytdbot.docs function sendMessage
```
"""


def python_name(name):
    """The schema says ``message``, the class is ``Message``."""
    return name[0].upper() + name[1:]


def schema_name(name):
    return name[0].lower() + name[1:]


def plain(text):
    text = ROLE.sub(lambda m: m.group(1).rsplit(".", 1)[-1], text or "")
    return re.sub(r"\s+", " ", re.sub(r"[`\\]", "", text)).strip()


def first_sentence(text, limit=150):
    text = plain(text)
    found = re.match(r"(.*?[a-zA-Z0-9)]{3})\. (?=[A-Z])", text)
    text = (found.group(1) if found else text).rstrip(".")
    return text if len(text) <= limit else text[: limit - 1].rsplit(" ", 1)[0] + "…"


def python_block(code):
    return f"```python\n{code}\n```\n\n"


def read_docstring(doc):
    """Split a docstring into its text, example, parameters and result."""
    parts = defaultdict(str)
    found = re.split(
        r"^(Parameters|Returns|Raises|Example):?[ \t]*$",
        inspect.cleandoc(doc or ""),
        flags=re.MULTILINE,
    )
    for title, body in zip(found[1::2], found[2::2]):
        parts[title] = textwrap.dedent(body.strip("\n")).strip()

    params = {}
    for match in re.finditer(
        r"^([\w\\*]+)(?: \((.*?)\))?:[ \t]*\n((?:[ \t]+.*(?:\n|$)|\n)+)",
        parts["Parameters"] + "\n",
        re.MULTILINE,
    ):
        name, kind, text = match.groups()
        params[name.strip("\\*")] = (
            re.sub(r":class:`~?(?:pytdbot\.)?([\w.]+)`", r"\1", kind or "")
            .replace(", *optional*", "")
            .replace("``", ""),
            textwrap.dedent(text).strip(),
        )

    example = re.sub(r"^\.\. code-block:: python\s*\n", "", parts["Example"])
    example = re.sub(
        r"^>>> ?", "", textwrap.dedent(example).strip(), flags=re.MULTILINE
    )
    return found[0].strip(), example, params, parts["Returns"]


class Reference:
    def __init__(self):
        self.lookup = get_lookup()
        api = self.lookup.td_api
        self.methods, self.types = api["functions"], api["types"]
        self.updates, self.classes = api["updates"], api["classes"]
        self.shortcuts = {f"{h['on']}.{h['name']}": h for h in self.lookup.helpers}
        self.kinds = {
            **{python_name(name): "type" for name in self.types},
            **{python_name(name): "update" for name in self.updates},
            **dict.fromkeys(self.classes, "class"),
            **dict.fromkeys(self.methods, "method"),
        }
        self.unions = {
            frozenset(map(python_name, entry["types"])): name
            for name, entry in self.classes.items()
            if len(entry["types"]) > 1
        }
        self.search = []

        self.returned_by, self.used_in = defaultdict(list), defaultdict(list)
        for name, method in self.methods.items():
            self.returned_by[self.innermost(method["type"])].append(name)
        for group in (self.methods, self.types, self.updates):
            for name, entry in group.items():
                user = name if group is self.methods else python_name(name)
                for used in {self.innermost(a["type"]) for a in entry["args"].values()}:
                    self.used_in[used].append(user)

    # Links

    @staticmethod
    def innermost(kind):
        while found := VECTOR.match(kind):
            kind = found.group(1)
        return PYTHON_TYPES.get(kind, python_name(kind))

    def url(self, name, root):
        kind = self.kinds.get(name)
        if kind in ("type", "update"):
            name = schema_name(name)
        elif not kind:
            if name in self.shortcuts:
                kind = "shortcut"
            elif name in SECTIONS:
                return root + SECTIONS[name]
            else:
                return None
        return f"{root}{FOLDERS[kind]}/{name}/"

    def link(self, name, root, label=None):
        label = html.escape(label or name)
        url = self.url(name, root)
        return f'<a href="{url}">{label}</a>' if url else label

    def text(self, text, root):
        """One paragraph of a description as HTML, with the names in it linked."""
        kept = []

        def keep(markup):
            kept.append(markup)
            return f"\0{len(kept) - 1}\0"

        def role(match):
            target = match.group(1).removeprefix("pytdbot.")
            last = target.rsplit(".", 1)[-1]
            for name in (target, target.removeprefix("types."), last):
                if self.url(name, root):
                    return keep(f"<code>{self.link(name, root, last)}</code>")
            return keep(f"<code>{html.escape(last)}</code>")

        def code(match):
            name = match.group(1) or match.group(2)
            known = self.kinds.get(name)
            label = self.link(name, root) if known else html.escape(name, quote=False)
            return keep(f"<code>{label}</code>")

        def name(match):
            word = match.group()
            if "_" in word:
                return keep(f"<code>{word}</code>")
            for candidate in (word, python_name(word)):
                if candidate in self.kinds:
                    return keep(f"<code>{self.link(candidate, root)}</code>")
            return word

        text = re.sub(r"\s+", " ", text or "").strip()
        text = re.sub(r"\bnull\b(?! JSON)", "None", text)
        text = CODE.sub(code, ROLE.sub(role, text)).replace("\\*", "*")
        text = MARKDOWN_LINK.sub(
            lambda m: keep(f'<a href="{html.escape(m[2])}">{html.escape(m[1])}</a>'),
            text,
        )
        text = BARE_LINK.sub(
            lambda m: keep(f'<a href="{html.escape(m[0])}">{html.escape(m[0])}</a>'),
            text,
        )
        text = NAME.sub(name, html.escape(text, quote=False))
        while "\0" in text:
            text = re.sub("\0(\\d+)\0", lambda m: kept[int(m.group(1))], text)
        return text

    def schema_type(self, kind, root):
        if found := VECTOR.match(kind):
            return f"list[{self.schema_type(found.group(1), root)}]"
        return PYTHON_TYPES.get(kind) or self.link(python_name(kind), root)

    def annotation(self, annotation, root):
        """An annotation of Python code as HTML, with the names in it linked."""
        annotation = re.sub(r"\b(?:pytdbot|types|filters)\.", "", annotation)
        names = [part.strip() for part in annotation.split("|")]
        # A union of every type in a class is shown as the class
        union = self.unions.get(frozenset(names) - {"None"})
        if union:
            optional = " | None" if "None" in names else ""
            return self.link(union, root) + optional
        return re.sub(
            r"\w+", lambda m: self.link(m.group(), root), html.escape(annotation, False)
        )

    # Parts of a page

    def params(self, rows, root, prefix=""):
        """rows: name, HTML of the type, HTML of a note, description"""
        items = []
        for name, kind, note, text in rows:
            anchor = prefix + name.lstrip("*")
            items.append(
                f'<div id="{anchor}"><dt><b>{html.escape(name)}</b><span>{kind}</span>'
                f"{f'<i>{note}</i>' if note else ''}</dt><dd>{self.text(text, root)}</dd></div>"
            )
        return f'<dl class="params">{"".join(items)}</dl>\n\n' if items else ""

    def uses(self, title, names, root):
        names = sorted(set(names), key=str.lower)
        if not names:
            return ""
        items = [f"<li><code>{self.link(name, root)}</code></li>" for name in names]
        out = f'## {title}\n\n<ul class="used">{"".join(items[:SHOWN])}</ul>\n\n'
        if len(items) > SHOWN:
            out += (
                f"<details><summary>{len(items) - SHOWN} more</summary>"
                f'<ul class="used">{"".join(items[SHOWN:])}</ul></details>\n\n'
            )
        return out

    def paragraphs(self, text, root):
        text = re.sub(r"\.\. (?:note|warning)::", "", text)
        return "".join(
            f"<p>{self.text(part, root).rstrip('.')}.</p>\n\n"
            for part in re.split(r"\n\s*\n", text)
            if part.strip()
        )

    @staticmethod
    def page(path, title, description, body, anchor=None, alias=None):
        heading = title
        if anchor:
            heading = f"{title.replace('_', chr(92) + '_')} {{ #{anchor} .api-title }}"
        # An empty link with an ID is how autorefs marks a second anchor
        body = f"[](){{ #{alias} }}\n\n{body}" if alias else body
        with mkdocs_gen_files.open(f"reference/{path}.md", "w") as file:
            file.write(
                f"---\ntitle: {json.dumps(title)}\n"
                f"description: {json.dumps(first_sentence(description, 180), ensure_ascii=False)}\n"
                f"---\n\n# {heading}\n\n{body}"
            )

    def index(self, name, kind, text, url=None):
        entry = [name, kind, first_sentence(text, 90)]
        self.search.append([*entry, url] if url else entry)

    # Pages of TDLib

    def example_value(self, kind, name):
        if found := VECTOR.match(kind):
            return f"[{self.example_value(found.group(1), name)}]"
        python = PYTHON_TYPES.get(kind)
        if name == "chat_id":
            return "message.chat_id"
        if name in ("message_id", "message_ids"):
            return "message.id"
        if python == "int":
            if name == "limit":
                return "100"
            return name if re.search(r"ids?$", name) else "0"
        if python:
            values = {"float": "0.0", "str": '"..."', "bytes": 'b"..."', "bool": "True"}
            return values[python]
        target = python_name(kind)
        if target in self.classes:
            target = python_name(self.classes[target]["types"][0])
        fields = self.types.get(schema_name(target), {}).get("args")
        return f"types.{target}({'...' if fields else ''})"

    def example(self, name, method):
        """A call with the parameters that matter, flags are off by default."""
        args = method["args"]
        given = [
            f"{key}={self.example_value(arg['type'], key)}"
            for key, arg in args.items()
            if len(args) == 1 or not (arg["is_optional"] or arg["type"] == "Bool")
        ]
        call = f"result = await client.{name}({', '.join(given)})"
        if len(call) > 72:
            inner = "".join(f"    {arg},\n" for arg in given)
            call = f"result = await client.{name}(\n{inner})"
        return python_block(call)

    def write_method(self, name, method):
        root = "../../"
        rows = [
            (
                key,
                self.schema_type(arg["type"], root),
                "optional" if arg["is_optional"] else "",
                arg["description"],
            )
            for key, arg in method["args"].items()
        ]
        body = f"<p>{self.text(method['description'], root)}.</p>\n\n"
        body += self.example(name, method)
        if rows:
            body += "## Parameters { #_parameters }\n\n" + self.params(rows, root)
        body += (
            f"## Returns {{ #_returns }}\n\n<p><code>{self.schema_type(method['type'], root)}</code>, "
            f"or an <code>{self.link('Error', root)}</code> when the request fails.</p>\n\n"
        )
        shortcuts = [
            label
            for label, helper in self.shortcuts.items()
            if f"Client.{name}`" in (helper.get("doc") or "")
        ]
        body += self.uses("Shortcuts", shortcuts, root)
        self.page(
            f"functions/{name}",
            name,
            method["description"],
            body,
            f"pytdbot.functions.{name}",
            None if f"Client.{name}" in self.shortcuts else f"pytdbot.Client.{name}",
        )
        self.index(name, "method", method["description"])

    def write_type(self, name, entry, kind):
        root = "../../"
        label, parent = python_name(name), entry.get("type") or ""
        body = f"<p>{self.text(entry['description'], root)}.</p>\n\n"
        if kind == "update":
            body += python_block(
                f"@client.on_{name}()\n"
                f"async def handler(client: Client, update: types.{label}):\n    ..."
            )
        elif parent in self.classes:
            others = len(self.classes[parent]["types"])
            link = f"<code>{self.link(parent, root)}</code>"
            body += (
                f"<p>One of the {others} types of {link}.</p>\n\n"
                if others > 1
                else f"<p>The only type of {link}.</p>\n\n"
            )

        rows = []
        for key, arg in entry["args"].items():
            optional = arg["is_optional"] and arg["type"] not in PYTHON_TYPES
            shown = self.schema_type(arg["type"], root) + " | None" * optional
            rows.append((key, shown, "", arg["description"]))
        if rows:
            body += "## Fields { #_fields }\n\n" + self.params(rows, root)

        shortcuts = [s for s, h in self.shortcuts.items() if h["on"] in (label, parent)]
        body += self.uses("Shortcuts", shortcuts, root)
        body += self.uses("Returned by", self.returned_by[label], root)
        body += self.uses("Appears in", self.used_in[label], root)
        self.page(
            f"{FOLDERS[kind]}/{name}",
            label,
            entry["description"],
            body,
            f"pytdbot.types.{label}",
        )
        self.index(label, kind, entry["description"])

    def write_class(self, name, entry):
        root = "../../"
        first = python_name(entry["types"][0])
        members = [
            (python_name(t), (self.types.get(t) or self.updates.get(t) or {}))
            for t in entry["types"]
        ]
        listed = "".join(
            f'<li><a href="{self.url(member, root)}">{member}</a>'
            f"<span>{html.escape(first_sentence(about.get('description')))}</span></li>"
            for member, about in members
        )
        body = (
            f"<p>{self.text(entry['description'], root)}.</p>\n\n"
            "<p>A value of this class is always one of the types below. Find out which with "
            f"<code>isinstance(value, types.{first})</code>.</p>\n\n"
            f'## Types\n\n<ul class="entries">{listed}</ul>\n\n'
        )
        body += self.uses("Returned by", self.returned_by[name], root)
        body += self.uses("Appears in", self.used_in[name], root)
        self.page(
            f"classes/{name}",
            name,
            entry["description"],
            body,
            f"pytdbot.classes.{name}",
        )
        self.index(name, "class", entry["description"])

    # Pages of Pytdbot

    def signature(self, function, docs, root):
        """Rows for the parameters of a function, documented by its docstring."""
        rows = []
        for name, param in inspect.signature(function).parameters.items():
            if name in ("self", "is_from_plugin", "loop"):
                continue
            kind, text = docs.get(name, ("", ""))
            if param.annotation is not param.empty:
                kind = str(param.annotation).strip("'\"")
            stars = {param.VAR_POSITIONAL: "*", param.VAR_KEYWORD: "**"}
            note = ""
            if param.default is not param.empty:
                note = f"default <code>{html.escape(repr(param.default), False)}</code>"
            rows.append(
                (
                    stars.get(param.kind, "") + name,
                    self.annotation(kind, root),
                    note,
                    DEFAULT.sub(".", text).removesuffix("."),
                )
            )
        return rows

    def members(self, owner, names, root):
        out = ""
        for name in names:
            function = getattr(owner, name)
            text, example, docs, returns = read_docstring(function.__doc__)
            url = {pytdbot.Client: "client", ClientManager: "other"}[owner]
            anchor = f"pytdbot.{owner.__name__}.{name}"
            out += f"### {name.replace('_', chr(92) + '_')} {{ #{anchor} }}\n\n"
            out += self.paragraphs(text, root)
            out += python_block(example) if example else ""
            out += self.params(self.signature(function, docs, root), root, f"{name}.")
            if returns:
                out += f"<p>Returns {self.text(returns, root).rstrip('.')}.</p>\n\n"
            self.index(f"{owner.__name__}.{name}", "shortcut", text, f"{url}/#{anchor}")
        return out

    def write_shortcut(self, label, helper):
        root = "../../"
        on, name = helper["on"], helper["name"]
        text, example, docs, returns = read_docstring(helper.get("doc"))

        # Most shortcuts leave their parameters to the method they call
        target = re.search(r"Client\.(\w+)`", text)
        target = target.group(1) if target else name
        inherited = self.shortcuts.get(f"Client.{target}") or {}
        inherited = read_docstring(inherited.get("doc"))[2]
        schema = self.methods.get(target, {}).get("args", {})

        rows, required = [], []
        for arg in helper["args"]:
            key, note = arg["name"].lstrip("*"), ""
            kind, about = docs.get(key) or inherited.get(key) or ("", "")
            about = (
                about or schema.get(key, {}).get("description") or COMMON.get(key) or ""
            )
            if not arg.get("optional"):
                required.append(key)
            elif "default" in arg:
                note = f"default <code>{html.escape(arg['default'], False)}</code>"
            rows.append(
                (
                    arg["name"],
                    self.annotation(arg.get("type") or kind, root),
                    note,
                    DEFAULT.sub(".", about).removesuffix("."),
                )
            )

        call = f"{OWNERS.get(on, 'query')}.{name}"
        attribute = inspect.getattr_static(getattr(types, on, None), name, None)
        if not isinstance(attribute, property):
            call += f"({', '.join(f'{key}=...' for key in required)})"
            call = f"await {call}" if helper.get("async") else call
        body = self.paragraphs(text, root) + python_block(example or call)
        if rows:
            body += "## Parameters { #_parameters }\n\n" + self.params(rows, root)
        result = helper.get("returns")
        if result:
            body += f"## Returns {{ #_returns }}\n\n<p><code>{self.annotation(result, root)}</code></p>\n\n"
        elif returns:
            body += (
                f"## Returns {{ #_returns }}\n\n<p>{self.text(returns, root)}</p>\n\n"
            )
        self.page(f"helpers/{label}", label, text, body, f"pytdbot.{label}")
        self.index(label, "shortcut", text)

    def write_client(self):
        root, client = "../", pytdbot.Client
        docs = read_docstring(client.__doc__)[2]
        attributes = [
            (name, self.annotation(kind, root), "", text)
            for name, kind, text in CLIENT_ATTRIBUTES
        ]
        self.index("Client", "class", "One bot or one account", "client/")
        body = (
            "A client is one bot or one account. You register handlers on it and call "
            "Telegram through it. The [client guide](../guides/client.md) shows how the "
            "options work together.\n\n## Options { #pytdbot.Client }\n\n"
            + self.params(self.signature(client.__init__, docs, root), root)
            + "## Starting and stopping\n\n"
            + self.members(client, ("run", "start", "idle", "stop"), root)
            + "## Handlers\n\n<p>The decorators also work on the class itself, as in "
            "<code>@Client.on_message()</code>. That is how "
            '<a href="../../guides/plugins/">plugins</a> register theirs.</p>\n\n'
            + self.members(
                client,
                ("on_message", "on_command", "initializer", "finalizer"),
                root,
            )
            + "### on\\_update… { #pytdbot.Client.on_update }\n\n"
            f"<p>Each of the {len(self.updates)} <a href='../updates/'>updates</a> of TDLib "
            "has a decorator with its name, such as <code>on_updateNewCallbackQuery</code>. "
            "They take <code>filters</code>, <code>position</code> and "
            "<code>timeout</code>.</p>\n\n"
            + self.members(
                client,
                (
                    "add_handler",
                    "remove_handler",
                    "add_command",
                    "remove_command",
                    "reload_plugins",
                ),
                root,
            )
            + "## Requests\n\n"
            f"<p>The client has all {len(self.methods):,} <a href='../functions/'>methods of "
            "TDLib</a> and the <a href='../helpers/'>shortcuts</a> for the common ones. The "
            "ones below send any request by its name.</p>\n\n"
            + self.members(client, ("invoke", "call_method", "getServerStats"), root)
            + "## Attributes\n\n"
            + self.params(attributes, root, "attribute.")
        )
        about = "The options, lifecycle, handlers and requests of a client"
        self.page("client", "Client", about, body)

    def write_other(self):
        root = "../"
        manager = read_docstring(ClientManager.__init__.__doc__)[2]
        plugins = types.Plugins
        docs = (
            read_docstring(plugins.__doc__)[2]
            or read_docstring(plugins.__init__.__doc__)[2]
        )
        errors = [
            (name, f"({getattr(exception, name).__base__.__name__})", "", text)
            for name, text in EXCEPTIONS.items()
        ]
        self.index(
            "ClientManager", "class", "Runs several clients", SECTIONS["ClientManager"]
        )
        self.index(
            "Plugins", "class", "The folder to load handlers from", SECTIONS["Plugins"]
        )
        self.index("filters.create", "shortcut", "Make a filter", SECTIONS["Filter"])
        for name, text in EXCEPTIONS.items():
            self.index(name, "class", text, f"other/#exception.{name}")
        body = (
            "The other classes you can import from `pytdbot`.\n\n"
            "## ClientManager { #pytdbot.ClientManager }\n\n"
            "Runs several clients on one TDLib. See "
            "[Multiple clients](../guides/multiple-clients.md).\n\n"
            + self.params(
                self.signature(ClientManager.__init__, manager, root), root, "manager."
            )
            + self.members(
                ClientManager, ("start", "add_client", "delete_client", "close"), root
            )
            + "## Plugins { #plugins }\n\nTells a client which folder to load handlers "
            "from. See [Plugins](../guides/plugins.md).\n\n"
            + self.params(
                self.signature(plugins.__init__, docs, root), root, "plugins."
            )
            + "## Filters { #filters }\n\n`filters.create(func)` makes a filter from a "
            "function that takes the client and the update and returns true or false. The "
            "function may be async. See [Filters](../guides/filters.md).\n\n"
            + python_block(
                "from pytdbot import filters\n\n"
                "is_private = filters.create(lambda _, message: message.is_private)"
            )
            + "## Exceptions { #exceptions }\n\nImport them from `pytdbot.exception`. A "
            "request that fails does not raise, it returns "
            "[`Error`][pytdbot.types.Error]. See [Errors](../guides/errors.md).\n\n"
            + self.params(errors, root, "exception.")
        )
        about = "ClientManager, Plugins, filters and exceptions"
        self.page("other", "Other classes", about, body)

    # Lists

    def write_list(self, folder, title, about, entries):
        """entries: name, URL and description"""
        # Every update begins with the same word, so the next one sorts it
        prefix = "Update" if folder == "updates" else ""
        hint = ", such as message" if prefix else ""
        groups = defaultdict(list)
        for entry in entries:
            name = entry[0].removeprefix(prefix)
            groups[
                name.split(".")[0] if folder == "helpers" else name[0].upper()
            ].append((name, *entry[1:]))
        order = list(groups) if folder == "helpers" else sorted(groups)
        body = (
            f'{about}\n\n<div class="filter" hidden><input type="search" '
            f'placeholder="Filter by name{hint}" aria-label="Filter by name">'
            "<output></output></div>\n\n"
        )
        if folder != "helpers":
            letters = "".join(f'<a href="#{letter}">{letter}</a>' for letter in order)
            body += f'<p class="letters-index">{letters}</p>\n\n'
        start = f"<i>{prefix}</i>" if prefix else ""
        for group in order:
            items = "".join(
                f'<li><a href="{url}/">{start}{name}</a>'
                f"<span>{html.escape(first_sentence(text, 110))}</span></li>"
                for name, url, text in sorted(groups[group], key=lambda e: e[0].lower())
            )
            body += f'## {group} {{ #{group} }}\n\n<ul class="entries">{items}</ul>\n\n'
        self.page(f"{folder}/index", title, plain(about), body)

    def write_lists(self):
        version = self.lookup.stats()["tdlib_version"]
        self.write_list(
            "functions",
            "Methods",
            f"The {len(self.methods):,} methods of TDLib {version}. Each one is an async "
            "method of the client. It takes keyword arguments and returns its result, or "
            "an [`Error`][pytdbot.types.Error].",
            [(name, name, e["description"]) for name, e in self.methods.items()],
        )
        self.write_list(
            "types",
            "Types",
            f"The {len(self.types):,} types of TDLib {version}. They are classes in "
            "`pytdbot.types` and take keyword arguments.",
            [(python_name(n), n, e["description"]) for n, e in self.types.items()],
        )
        self.write_list(
            "updates",
            "Updates",
            f"The {len(self.updates):,} updates of TDLib {version}. Handle any of them "
            "with the decorator that has its name, such as "
            "`@client.on_updateNewCallbackQuery()`.",
            [(python_name(n), n, e["description"]) for n, e in self.updates.items()],
        )
        self.write_list(
            "classes",
            "Classes",
            f"The {len(self.classes):,} classes of TDLib {version}. A class groups types: "
            "a field such as `Message.content` holds one of the types of "
            "`MessageContent`.",
            [(name, name, e["description"]) for name, e in self.classes.items()],
        )
        self.write_list(
            "helpers",
            "Shortcuts",
            f"The {len(self.shortcuts):,} methods and properties that Pytdbot adds to the "
            "client, messages, queries and files, and the functions in `pytdbot.utils`.",
            [(n, n, h.get("description")) for n, h in self.shortcuts.items()],
        )
        self.page(
            "index",
            "API reference",
            "Every method, type and update of TDLib in Python, and the shortcuts on top",
            OVERVIEW.format(
                version=version,
                helpers=len(self.shortcuts),
                methods=len(self.methods),
                types=len(self.types),
                updates=len(self.updates),
                classes=len(self.classes),
            ),
        )

    def write(self):
        for name, method in self.methods.items():
            self.write_method(name, method)
        for name, entry in self.types.items():
            self.write_type(name, entry, "type")
        for name, entry in self.updates.items():
            self.write_type(name, entry, "update")
        for name, entry in self.classes.items():
            self.write_class(name, entry)
        for label, helper in self.shortcuts.items():
            self.write_shortcut(label, helper)
        self.write_client()
        self.write_other()
        self.write_lists()
        with mkdocs_gen_files.open("search/reference.json", "w") as file:
            json.dump(
                {"folders": FOLDERS, "entries": self.search},
                file,
                ensure_ascii=False,
                separators=(",", ":"),
            )


Reference().write()
