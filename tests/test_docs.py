"""Run every Python example of the documentation.

Only TDLib is replaced. The fake one checks each request against the schema and
answers with objects of the type that the schema promises. The handlers of an
example then receive the updates they listen to, and none of them may fail.
"""

import ast
import asyncio
import importlib
import inspect
import json
import logging
import re
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

from pytdbot import Client, ClientManager
from pytdbot.ai.lookup import get_lookup
from pytdbot.handlers.handler import Handler
from pytdbot.utils import dict_to_obj, obj_to_dict

ROOT = Path(__file__).parent.parent
PAGES = [
    *sorted((ROOT / "docs").rglob("*.md")),
    ROOT / "README.md",
    ROOT / "pytdbot" / "ai" / "SKILL.md",
]
API = get_lookup().td_api
FENCE = re.compile(r"^( *)```python([^\n]*)\n(.*?)^\1```", re.MULTILINE | re.DOTALL)
HEADER = """\
import asyncio
from pytdbot import Client, types

"""
# What an example may use without defining it
GIVEN = {
    "client": "Client",
    "message": "types.Message",
    "query": "types.UpdateNewCallbackQuery",
    "chat_id": "int",
    "user_id": "int",
    "message_id": "int",
    "topic_id": "int",
    "charge_id": "str",
    "query_id": "str",
    "remote_id": "str",
}
STUBS = """
async def make_report() -> str:
    return "report.pdf"
"""
ME, USER, CHAT = 7, 1001, -1001234567890


def examples():
    for page in PAGES:
        if "snippets" in page.parts:
            continue
        text = page.read_text(encoding="utf-8")
        for match in FENCE.finditer(text):
            line = text.count("\n", 0, match.start()) + 2
            title = re.search(r'title="([^"]+)"', match.group(2))
            code = textwrap.dedent(match.group(3))
            name = f"{page.relative_to(ROOT).as_posix()}:{line}"
            yield pytest.param(code, title and title.group(1), id=name)
    for path in sorted((ROOT / "examples").glob("*.py")):
        code = path.read_text(encoding="utf-8")
        yield pytest.param(code, path.name, id=f"examples/{path.name}")


def is_script(code):
    """A whole program, and not a few lines from the middle of one"""
    return "asyncio.run(" in code and "Client(" in code


def as_module(code):
    """The example as a file that a type checker accepts"""
    if is_script(code):
        return code
    arguments = ", ".join(f"{name}: {kind}" for name, kind in GIVEN.items())
    imports = [n for n in code.splitlines() if re.match(r"(from|import) .*[^(]$", n)]
    body = "\n".join(n for n in code.splitlines() if n not in imports)
    return "\n".join(
        [
            HEADER,
            *imports,
            STUBS,
            f"async def example({arguments}):",
            textwrap.indent(body, "    "),
            "    await asyncio.sleep(0)",
        ]
    )


# The fake TDLib


def entry(name):
    for group in ("functions", "types", "updates"):
        if name in API[group]:
            return API[group][name]
    raise AssertionError(f"TDLib has no {name}")


def check(value, kind, where):
    """Fail unless the value is what the schema asks for"""
    if kind.startswith("vector<"):
        assert isinstance(value, list), f"{where} must be a list, not {value!r}"
        for item in value:
            check(item, kind[7:-1], f"{where}[]")
    elif kind == "Bool":
        assert isinstance(value, bool), f"{where} must be a bool, not {value!r}"
    elif kind in ("int32", "int53"):
        assert type(value) is int, f"{where} must be an int, not {value!r}"
    elif kind == "int64":
        assert type(value) in (int, str), f"{where} must be an int, not {value!r}"
    elif kind == "double":
        assert type(value) in (int, float), f"{where} must be a number, not {value!r}"
    elif kind in ("string", "bytes"):
        assert isinstance(value, str), f"{where} must be a string, not {value!r}"
    else:
        assert isinstance(value, dict), f"{where} must be {kind}, not {value!r}"
        name = value["@type"]
        known = entry(name)
        assert kind in (known["type"], name, name[0].upper() + name[1:]), (
            f"{where} must be {kind}, not {name}"
        )
        check_arguments(value, known, name)


def check_arguments(value, known, name):
    for key, item in value.items():
        if key[0] == "@":
            continue
        assert key in known["args"], f"{name} has no {key}"
        if item is not None:
            check(item, known["args"][key]["type"], f"{name}.{key}")


def make(kind, depth=0):
    """An object of this type, with something in all of its fields"""
    if kind.startswith("vector<"):
        return [make(kind[7:-1], depth + 1)] if depth < 5 else []
    if kind == "Bool":
        return False
    if kind in ("int32", "int53"):
        return 1
    if kind == "int64":
        return "1"
    if kind == "double":
        return 1.0
    if kind == "bytes":
        return "WyJwYWdlIiwxXQ=="
    if kind == "string":
        return "text"
    if kind in API["classes"]:
        kind = next(
            n
            for group in ("types", "updates")
            for n, known in API[group].items()
            if known["type"] == kind
        )
    else:
        kind = next(n for n in (kind, kind[0].lower() + kind[1:]) if n in API["types"])
    return made(kind, depth)


def made(name, depth=0, **fields):
    value = {"@type": name}
    for key, argument in entry(name)["args"].items():
        if key in fields:
            value[key] = fields[key]
        elif depth < 5 and not argument["is_optional"]:
            value[key] = make(argument["type"], depth + 1)
        elif depth == 0 and argument["type"] in ("string", "bytes"):
            value[key] = make(argument["type"])
    return value


def text(value):
    return {
        "@type": "messageText",
        "text": {"@type": "formattedText", "text": value, "entities": []},
    }


def new_message(content, *, outgoing=False, chat_id=CHAT, **fields):
    return made(
        "message",
        id=5 << 20,
        chat_id=chat_id,
        sender_id={"@type": "messageSenderUser", "user_id": ME if outgoing else USER},
        is_outgoing=outgoing,
        ephemeral_message_id=0,
        content=content,
        **fields,
    )


class FakeTDLib:
    def __init__(self):
        self.requests = []

    async def invoke(self, client, request):
        request = json.loads(json.dumps(obj_to_dict(dict(request))))
        name = request["@type"]
        assert name in API["functions"], f"TDLib has no method {name}"
        known = API["functions"][name]
        check_arguments(request, known, name)
        self.requests.append(request)
        await asyncio.sleep(0)
        answer = getattr(self, name, None)
        result = answer(request) if answer else make(known["type"])
        return dict_to_obj(result, client)

    def getMe(self, request):
        return self.getUser({"user_id": ME})

    def getUser(self, request):
        names = made("usernames", editable_username="your_bot")
        return made("user", id=request["user_id"], first_name="Sara", usernames=names)

    def getChat(self, request):
        return made("chat", id=request["chat_id"], title="Sara")

    def getMessage(self, request):
        return new_message(text("Hi"), chat_id=request["chat_id"])

    getRepliedMessage = getMessage

    def getChatMember(self, request):
        return made("chatMember", status=made("chatMemberStatusCreator"))

    def parseTextEntities(self, request):
        plain = re.sub(r"<[^>]+>", "", request["text"])
        return {"@type": "formattedText", "text": plain, "entities": []}

    def sendMessage(self, request):
        kind = request["input_message_content"]["@type"].removeprefix("inputMessage")
        kind = "Text" if kind == "Forwarded" else kind
        known = entry(f"message{kind}")
        assert known["type"] == "MessageContent"
        content = text("Hi") if kind == "Text" else made(f"message{kind}")
        return new_message(content, outgoing=True, chat_id=request["chat_id"])

    def editMessageText(self, request):
        return new_message(text("Hi"), outgoing=True)

    def downloadFile(self, request):
        local = made("localFile", path="file.pdf", is_downloading_completed=True)
        return made("file", id=request["file_id"], local=local)


@pytest.fixture
def tdlib(monkeypatch):
    """Clients that talk to a fake TDLib, and a clock that does not wait"""
    fake = FakeTDLib()
    sleep = asyncio.sleep

    async def start(self, wait_login=True):
        self.loop = asyncio.get_running_loop()
        self.is_running = self.is_authenticated = True
        self.options.update(my_id=ME, message_text_length_max=4096)
        self.me = await self.getMe()

    async def stop(self):
        self.is_running = False

    async def add_client(self, client, start_client=False):
        client.client_id = id(client)
        await client.start()

    async def start_manager(self):
        for client in self.wanted:
            await client.start()

    async def nothing(self, *args, **kwargs):
        return True

    def manager(self, clients=None, *args, **kwargs):
        asyncio.get_running_loop()
        self.wanted = clients or []

    created = []
    init = Client.__init__

    def remember(self, *args, **kwargs):
        created.append(self)
        kwargs["token"] = f"{ME}:TOKEN" if kwargs.get("token") else None
        init(self, *args, **kwargs)

    monkeypatch.setattr(Client, "__init__", remember)
    monkeypatch.setattr(Client, "invoke", fake.invoke_for())
    monkeypatch.setattr(Client, "start", start)
    monkeypatch.setattr(Client, "stop", stop)
    monkeypatch.setattr(Client, "idle", lambda self: sleep(0.05))
    monkeypatch.setattr(ClientManager, "__init__", manager)
    monkeypatch.setattr(ClientManager, "start", start_manager)
    monkeypatch.setattr(ClientManager, "add_client", add_client)
    monkeypatch.setattr(ClientManager, "delete_client", nothing)
    monkeypatch.setattr(ClientManager, "close", nothing)
    monkeypatch.setattr(asyncio, "sleep", lambda delay, *a: sleep(min(delay, 0.001)))
    monkeypatch.setattr("time.sleep", lambda delay: None)
    monkeypatch.setattr("builtins.input", lambda question="": "12345")
    fake.created = created
    return fake


FakeTDLib.invoke_for = lambda self: lambda client, request: self.invoke(client, request)


def updates_for(client, requests):
    """The updates that the handlers of the client listen to"""
    texts = ["Hello", "12345"]
    for commands in (client._command_handlers, dict(client._prefix_handlers or [])):
        for command in commands:
            texts += [command, f"{command} 20", f"{command} text"]
    contents = [text(value) for value in texts]
    for name in (
        "messagePhoto",
        "messageDocument",
        "messageLocation",
        "messageContact",
        "messageUsersShared",
        "messageChatAddMembers",
        "messageWebAppDataReceived",
        "messageRichMessage",
        "messagePaymentSuccessfulBot",
    ):
        contents.append(made(name))
    reply = made("messageReplyToMessage", chat_id=CHAT, message_id=4 << 20)

    for kind in list(client._handlers):
        if kind == "updateNewMessage":
            for content in contents:
                for chat_id, fields in ((CHAT, {}), (USER, {"reply_to": reply})):
                    message = new_message(content, chat_id=chat_id, **fields)
                    yield {"@type": kind, "message": message}
        elif kind == "updateAuthorizationState":
            for state in ("WaitPhoneNumber", "WaitCode", "WaitPassword", "Ready"):
                name = f"authorizationState{state}"
                yield {"@type": kind, "authorization_state": made(name)}
        elif kind in ("updateNewCallbackQuery", "updateNewInlineCallbackQuery"):
            pressed = {"WyJwYWdlIiwxXQ=="} | set(
                re.findall(r'"data": "([^"]+)"', json.dumps(requests))
            )
            for data in pressed:
                payload = {"@type": "callbackQueryPayloadData", "data": data}
                yield made(kind, payload=payload)
        elif kind == "updateNewInlineQuery":
            yield made(kind, query="hello", offset="")
            yield made(kind, query="", offset="50")
        elif kind.startswith("update"):
            yield made(kind)


async def settle(coroutine):
    """Run it for a moment, some examples never end"""
    try:
        await asyncio.wait_for(coroutine, 0.3)
    except asyncio.TimeoutError:
        pass


async def run(code, tdlib, caplog, monkeypatch):
    client = Client(
        token="TOKEN",
        api_id=0,
        api_hash="API_HASH",
        files_directory="bot",
        database_encryption_key="KEY",
    )
    await client.start()
    message = dict_to_obj(new_message(text("Hello")), client)
    query = dict_to_obj(made("updateNewCallbackQuery"), client)
    namespace = {
        "__name__": "example",
        "client": client,
        "message": message,
        "query": query,
        "chat_id": CHAT,
        "user_id": USER,
        "message_id": 5 << 20,
        "topic_id": 3,
        "charge_id": "charge",
        "query_id": "query",
        "remote_id": "AgAD",
    }
    main = []
    monkeypatch.setattr(asyncio, "run", main.append)
    exec(HEADER + STUBS, namespace)  # noqa: S102
    if re.search(r"^ {0,4}return", code, re.MULTILINE) and not re.search(
        r"^\s*(async )?def ", code, re.MULTILINE
    ):
        code = f"async def _part():\n{textwrap.indent(code, '    ')}\nawait _part()"
    compiled = compile(code, "example", "exec", ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)
    result = eval(compiled, namespace)
    if inspect.iscoroutine(result):
        await settle(result)
    for coroutine in main:
        await settle(coroutine)

    # Handlers of plugins are registered on the class
    for value in list(namespace.values()):
        handler = getattr(value, "_handler", None)
        if isinstance(handler, Handler):
            if handler.commands:
                client.add_command(
                    handler.func,
                    *handler.commands,
                    filters=handler.filter,
                    prefix=handler.prefix,
                )
            else:
                client.add_handler(
                    handler.update_type,
                    handler.func,
                    filters=handler.filter,
                    inner_object=handler.inner_object,
                )

    for one in tdlib.created:
        if "Bot" in namespace and isinstance(namespace["Bot"], type):
            one.visits = 0
        if not one._handlers or not one.is_running and one.me is None:
            await one.start()
        one.is_running = True
        one._update_handlers()
        for update in updates_for(one, tdlib.requests):
            await settle(one._handle_update(dict_to_obj(update, one)))
    # Tasks that the handlers have started
    await asyncio.wait_for(asyncio.sleep(0.01), 1)
    for task in asyncio.all_tasks() - {asyncio.current_task()}:
        task.cancel()
    failed = [r for r in caplog.records if r.levelno >= logging.ERROR]
    for record in failed:
        error = record.exc_info and record.exc_info[1]
        raise AssertionError(record.getMessage()) from error


@pytest.mark.parametrize("code, title", list(examples()))
def test_example_runs(code, title, tdlib, caplog, monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    for name, value in (
        ("TOKEN", "7:TOKEN"),
        ("BOT_TOKEN", "7:TOKEN"),
        ("API_ID", "1"),
        ("API_HASH", "HASH"),
        ("DATABASE_KEY", "KEY"),
    ):
        monkeypatch.setenv(name, value)
    loop = asyncio.new_event_loop()
    try:
        loop.run_until_complete(run(code, tdlib, caplog, monkeypatch))
    finally:
        loop.close()


def test_examples_have_the_right_types(tmp_path):
    ty = shutil.which("ty")
    if not ty:
        pytest.skip("ty is not installed")
    names = {}
    for index, example in enumerate(examples()):
        path = tmp_path / f"example_{index}.py"
        path.write_text(as_module(example.values[0]), encoding="utf-8")
        names[path.name] = example.id
    rules = (
        "unknown-argument",
        "missing-argument",
        "invalid-argument-type",
        "invalid-explicit-return",
        "missing-attribute",
        "unresolved-reference",
        "import-not-found",
        "too-many-positional-arguments",
        "not-callable",
    )
    done = subprocess.run(
        [ty, "check", "--python", sys.executable, "--output-format", "concise"]
        + ["--project", str(tmp_path), "--extra-search-path", str(ROOT)]
        + ["--ignore", "all"]
        + [part for rule in rules for part in ("--error", rule)]
        + [str(tmp_path)],
        capture_output=True,
        text=True,
        check=False,
    )
    output = done.stdout + done.stderr
    for name, example in names.items():
        output = output.replace(str(tmp_path / name), example)
    # Every field of TDLib may be None, the examples do not check them all
    wrong = [
        line
        for line in output.splitlines()
        if "error[" in line
        and "`qrcode`" not in line
        and not re.search(r"(found|of type) `[^`]*\bNone\b", line)
    ]
    assert not wrong, "\n".join(wrong)


def test_home_page_bots_can_be_recorded(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "docs" / "snippets"))
    recorder = importlib.import_module("record")
    for name, scene in recorder.record_all().items():
        for key, events in scene["runs"].items():
            assert any(
                kind in event for event in events for kind in ("send", "edit", "toast")
            ), f"{name}.py sent nothing for {key}"
