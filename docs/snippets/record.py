"""Run the home page snippets and record what each of them does.

Every build of the docs does this, there is nothing to run by hand.

The snippets run on the real library. Only TDLib is replaced, with a small fake
which answers the requests they make. A scene has the lines that ran and the
messages that were sent, and the home page plays them back.
"""

from __future__ import annotations

import ast
import asyncio
import logging
import runpy
import sys
from html.parser import HTMLParser
from pathlib import Path

from pytdbot import Client
from pytdbot.utils import dict_to_obj, obj_to_dict

HERE = Path(__file__).parent
ME, USER, CHAT = 7, 1001, 1001

SCENES = {
    "commands": {
        "title": "Commands",
        "chat": "Word counter",
        "inputs": ["/start", "All of Telegram, in async Python"],
    },
    "buttons": {
        "title": "Buttons",
        "chat": "Coffee shop",
        "inputs": ["/order"],
        "press": ["Coffee", "Yes"],
    },
    "media": {
        "title": "Media",
        "chat": "File keeper",
        "inputs": ["/photo", {"file": "notes.pdf", "size": 48213}],
    },
    "rich": {"title": "Rich messages", "chat": "Road trip", "inputs": ["/trip"]},
    "account": {
        "title": "Your account",
        "chat": "Abdulrahman",
        "before": "Your Sukkari dates from Buraydah arrive on Friday",
        "inputs": ["!save"],
    },
}


class _Parser(HTMLParser):
    """Only what the snippets use: plain text and links"""

    def __init__(self, text: str):
        super().__init__()
        self.text = ""
        self.entities = []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        if tag != "a":
            raise ValueError(f"<{tag}> is not supported here")
        self.start = len(self.text)

    def handle_data(self, data):
        self.text += data

    def handle_endtag(self, tag):
        self.entities.append(
            {
                "@type": "textEntity",
                "offset": self.start,
                "length": len(self.text) - self.start,
                "type": {"@type": "textEntityTypeMentionName", "user_id": USER},
            }
        )


class _Strict(logging.Handler):
    """A handler that fails is only logged, but here it must stop the recording"""

    def __init__(self):
        super().__init__(logging.ERROR)
        self.failed = None

    def emit(self, record):
        self.failed = record.exc_info[1] if record.exc_info else record.getMessage()


class Recorder:
    def __init__(self, path: Path):
        self.path = path
        self.events: list[dict] = []
        self.messages: dict[int, dict] = {}
        self.next_id = 1
        self.statements = _statements(path)

    # Lines

    def trace(self, frame, event, arg):
        if frame.f_code.co_filename != str(self.path) or frame.f_code.co_name[0] == "<":
            return None
        if event == "line":
            lines = self.statements[frame.f_lineno]
            last = next((e for e in reversed(self.events) if "lines" in e), None)
            if not last or last["lines"] != lines:
                self.events.append({"lines": lines})
        return self.trace

    # TDLib

    def message(self, content: dict, *, outgoing: bool, sender: int, **fields) -> dict:
        message = {
            "@type": "message",
            "id": self.next_id << 20,
            "chat_id": CHAT,
            "sender_id": {"@type": "messageSenderUser", "user_id": sender},
            "is_outgoing": outgoing,
            "content": content,
            **fields,
        }
        self.messages[message["id"]] = message
        self.next_id += 1
        return message

    async def invoke(self, client: Client, request) -> object:
        request = obj_to_dict(dict(request))
        method = request.pop("@type")
        result = getattr(self, method)(request)
        return dict_to_obj(result, client)

    def getChat(self, request):
        name = "AYMEN" if request["chat_id"] == USER else "Saved Messages"
        return {"@type": "chat", "id": request["chat_id"], "title": name}

    def getMessage(self, request):
        return self.messages[request["message_id"]]

    def parseTextEntities(self, request):
        parsed = _Parser(request["text"])
        return {
            "@type": "formattedText",
            "text": parsed.text,
            "entities": parsed.entities,
        }

    def sendChatAction(self, request):
        kind = request["action"]["@type"].removeprefix("chatAction")
        if kind != "Cancel":
            self.events.append({"action": kind})
        return {"@type": "ok"}

    def sendMessage(self, request):
        content = _received(request["input_message_content"])
        message = self.message(content, outgoing=True, sender=ME)
        self.events.append({"send": self.shown(message, request)})
        return message

    def editMessageText(self, request):
        message = self.messages[request["message_id"]]
        message["content"] = _received(request["input_message_content"])
        self.events.append({"edit": self.shown(message, request)})
        return message

    def answerCallbackQuery(self, request):
        if request["text"]:
            self.events.append({"toast": request["text"]})
        return {"@type": "ok"}

    def getRepliedMessage(self, request):
        return self.messages[
            self.messages[request["message_id"]]["reply_to"]["message_id"]
        ]

    def getRemoteFile(self, request):
        return {"@type": "file", "id": 1}

    def downloadFile(self, request):
        return {
            "@type": "file",
            "id": 1,
            "local": {"@type": "localFile", "is_downloading_completed": True},
        }

    def shown(self, message: dict, request: dict) -> dict:
        content = message["content"]
        shown = {"id": message["id"] >> 20}
        kind = content["@type"]
        if kind == "messageText":
            text = content["text"]
            link = next(iter(text["entities"] or []), None)
            if link:
                end = link["offset"] + link["length"]
                shown["link"] = [link["offset"], end]
            shown["text"] = text["text"]
        elif kind == "messagePhoto":
            shown["photo"] = True
            shown["text"] = content["caption"]["text"]
        elif kind == "messageForwarded":
            shown["forwarded"] = True
        else:
            shown["html"] = content["html"]
        keyboard = request.get("reply_markup")
        if keyboard:
            shown["keyboard"] = [
                [{"text": b["text"], "data": b["type"]["data"]} for b in row]
                for row in keyboard["rows"]
            ]
        return shown


def _received(content: dict) -> dict:
    """What TDLib returns for the content that was sent"""
    kind = content["@type"]
    if kind == "inputMessageText":
        return {"@type": "messageText", "text": content["text"]}
    if kind == "inputMessagePhoto":
        return {"@type": "messagePhoto", "caption": content["caption"]}
    if kind == "inputMessageForwarded":
        return {"@type": "messageForwarded"}
    if kind == "inputMessageRichMessage":
        return {
            "@type": "messageRichMessage",
            "html": content["message"]["source"]["text"],
        }
    raise ValueError(kind)


def _statements(path: Path) -> dict[int, list[int]]:
    """The first and last line of the statement on every line"""
    found: dict[int, list[int]] = {}
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if not isinstance(node, ast.stmt):
            continue
        body = getattr(node, "body", None)
        end = body[0].lineno - 1 if body else node.end_lineno
        for line in range(node.lineno, end + 1):
            found[line] = [node.lineno, max(node.lineno, end)]
    return found


async def record(name: str, scene: dict) -> dict:
    path = HERE / f"{name}.py"
    recorder = Recorder(path)
    client = _load(path)
    strict = _Strict()
    client.logger.addHandler(strict)
    client.invoke = lambda request: recorder.invoke(client, request)
    client.options["my_id"] = ME
    client.loop = asyncio.get_running_loop()
    client._update_handlers()
    runs = {}

    async def feed(key: str, update: dict) -> list[dict]:
        recorder.events = []
        sys.settrace(recorder.trace)
        try:
            await client._handle_update(dict_to_obj(update, client))
        finally:
            sys.settrace(None)
        if strict.failed:
            raise RuntimeError(f"{path.name} failed on {key}") from strict.failed
        runs[key] = recorder.events
        return recorder.events

    async def press_all(events: list[dict]) -> None:
        for shown in [e.get("send") or e.get("edit") for e in events]:
            for button in [b for row in (shown or {}).get("keyboard", []) for b in row]:
                if button["data"] in runs:
                    continue
                await press_all(
                    await feed(
                        button["data"],
                        {
                            "@type": "updateNewCallbackQuery",
                            "id": "1",
                            "sender_user_id": USER,
                            "chat_id": CHAT,
                            "message_id": shown["id"] << 20,
                            "payload": {
                                "@type": "callbackQueryPayloadData",
                                "data": button["data"],
                            },
                        },
                    )
                )

    account = client.user_bot
    fields = {}
    if "before" in scene:
        before = recorder.message(_text(scene["before"]), outgoing=False, sender=USER)
        fields["reply_to"] = {
            "@type": "messageReplyToMessage",
            "chat_id": CHAT,
            "message_id": before["id"],
        }

    for value in scene["inputs"]:
        content = _text(value) if isinstance(value, str) else _document(value)
        message = recorder.message(
            content, outgoing=account, sender=ME if account else USER, **fields
        )
        key = value if isinstance(value, str) else value["file"]
        update = {"@type": "updateNewMessage", "message": message}
        await press_all(await feed(key, update))

    source = path.read_text(encoding="utf-8").splitlines()
    first = next(
        i for i, line in enumerate(source, 1) if line.startswith(("@", "def", "STOPS"))
    )
    last = next(i for i, line in enumerate(source, 1) if line.startswith("asyncio.run"))
    return {**scene, "account": account, "code": [first, last - 3], "runs": runs}


def _text(text: str) -> dict:
    return {
        "@type": "messageText",
        "text": {"@type": "formattedText", "text": text, "entities": []},
    }


def _document(file: dict) -> dict:
    remote = {"@type": "remoteFile", "id": "1", "uploaded_size": file["size"]}
    document = {"@type": "file", "id": 1, "remote": remote}
    return {
        "@type": "messageDocument",
        "document": {
            "@type": "document",
            "file_name": file["file"],
            "document": document,
        },
        "caption": {"@type": "formattedText", "text": "", "entities": []},
    }


def _load(path: Path) -> Client:
    """Run a snippet up to client.run() and return its client"""
    loaded = []

    def run(client):
        loaded.append(client)

        async def nothing():
            pass

        return nothing()

    # Snippets have a placeholder for the token, which Client refuses
    original = Client.run, Client._check_init_args, asyncio.run
    Client.run = run
    Client._check_init_args = lambda self: None
    asyncio.run = lambda coroutine: coroutine.close()
    try:
        runpy.run_path(str(path))
    finally:
        Client.run, Client._check_init_args, asyncio.run = original
    return loaded[0]


def record_all() -> dict:
    async def main():
        return {name: await record(name, scene) for name, scene in SCENES.items()}

    return asyncio.run(main())
