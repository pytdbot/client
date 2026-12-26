import asyncio
import hashlib
import hmac
import subprocess
import sys
import textwrap
import threading
import time
from urllib.parse import urlencode

import pytest
from test_client_request_flow import OfflineTdJson, make_client, manager_module

from pytdbot import Client, types, utils
from pytdbot.exception import AuthorizationError, StopHandlers


def new_message(message_id, text="hi", **fields):
    return {
        "@type": "updateNewMessage",
        "message": {
            "@type": "message",
            "id": message_id,
            "chat_id": 1,
            "content": {
                "@type": "messageText",
                "text": {"@type": "formattedText", "text": text, "entities": []},
            },
            **fields,
        },
    }


@pytest.fixture
async def running(tmp_path, monkeypatch):
    """Start clients connected to an offline TDLib"""

    monkeypatch.setattr(manager_module, "TdJson", OfflineTdJson)
    clients = []

    async def start(client=None, **kwargs):
        client = client or make_client(tmp_path, **kwargs)
        await client.start(wait_login=False)
        clients.append(client)
        updates = client.client_manager._ClientManager__tdjson.updates

        def push(*items):
            for item in items:
                updates.put({**item, "@client_id": client.client_id})

        return client, push

    yield start
    for client in clients:
        if client.is_running:
            await asyncio.wait_for(client.stop(), 2)


async def wait_for(condition):
    async def poll():
        while not condition():
            await asyncio.sleep(0.005)

    await asyncio.wait_for(poll(), 2)


async def test_awaiting_a_cancelled_task_does_not_kill_the_worker(running, caplog):
    client, push = await running(workers=1)
    handled = []

    @client.on_message()
    async def handler(_, message):
        if message.id == 1:
            task = asyncio.create_task(asyncio.sleep(9))
            task.cancel()
            await task
        handled.append(message.id)

    push(new_message(1), new_message(2))
    await wait_for(lambda: handled == [2])
    assert "awaited a cancelled task" in caplog.text


async def test_unknown_nested_type_does_not_drop_the_update(running):
    client, push = await running()
    handled = []

    @client.on_message()
    async def handler(_, message):
        handled.append(message.text)

    push(new_message(1, restriction_info={"@type": "futureType"}))
    await wait_for(lambda: handled == ["hi"])


async def test_updates_without_handlers_do_not_fill_the_queue(running):
    client, push = await running(workers=1, queue_size=5)
    handled = []
    release = asyncio.Event()

    @client.on_message()
    async def handler(_, message):
        await release.wait()
        handled.append(message.id)

    push(new_message(1))
    await wait_for(lambda: client.queue.empty())
    push(*[{"@type": "updateDeleteMessages"}] * 50)
    push(*[new_message(i) for i in range(2, 6)], {"@type": "updateFile"})
    await asyncio.sleep(0.1)
    release.set()
    await wait_for(lambda: handled == [1, 2, 3, 4, 5])


@pytest.mark.parametrize("workers", [1, None])
async def test_stop_handlers_in_finalizer(running, caplog, workers):
    client, push = await running(workers=workers)
    finalized = []

    @client.on_message()
    async def handler(_, message):
        pass

    @client.finalizer()
    async def finalizer(_, update):
        finalized.append(update)
        raise StopHandlers

    push(new_message(1))
    await wait_for(lambda: finalized)
    await asyncio.sleep(0.02)
    assert not client._Client__tasks
    assert "exception" not in caplog.text.lower()


async def test_handler_timeouts(running, caplog):
    client, push = await running(default_handlers_timeout=0.05)
    handled = []

    @client.on_command("own")
    async def own_error(_, message):
        raise asyncio.TimeoutError("from the handler")

    @client.on_command("slow", timeout=5)
    async def slow(_, message):
        await asyncio.sleep(0.15)
        handled.append("slow")

    @client.on_command("late")
    async def late(_, message):
        await asyncio.sleep(1)
        handled.append("late")

    push(new_message(1, "own"))
    await wait_for(lambda: "from the handler" in caplog.text)
    assert "timed out after" not in caplog.text

    # A longer timeout of the command is not limited by the default one
    push(new_message(2, "slow"))
    await wait_for(lambda: handled == ["slow"])

    push(new_message(3, "late"))
    await wait_for(lambda: "timed out after 0.05 seconds" in caplog.text)
    assert handled == ["slow"]


async def test_overridden_process_update_receives_every_update(running, tmp_path):
    seen = []

    class CustomClient(Client):
        async def process_update(self, update):
            seen.append(update["@type"])
            await super().process_update(update)

    client = CustomClient(
        api_id=1,
        api_hash="offline",
        database_encryption_key="offline",
        files_directory=str(tmp_path),
    )
    _, push = await running(client)
    push({"@type": "updateFile"})
    await wait_for(lambda: "updateFile" in seen)


async def test_one_bad_update_does_not_stop_the_receiver(running, caplog):
    client, push = await running()
    handled = []

    @client.on_message()
    async def handler(_, message):
        handled.append(message.id)

    @client.on_updateFile()
    async def on_file(_, update):
        pass

    push({"@type": "updateOption", "name": 1, "value": {"@type": "nope"}})
    push({"@type": "updateFutureThing"}, new_message(1))
    await wait_for(lambda: handled == [1])


async def test_rejected_login_is_raised_by_start(tmp_path, monkeypatch):
    class RejectingTdJson(OfflineTdJson):
        def send(self, client_id, request):
            if request["@type"] == "setTdlibParameters":
                self.updates.put(
                    {
                        "@type": "error",
                        "code": 400,
                        "message": "API_ID_INVALID",
                        "@extra": request["@extra"],
                        "@client_id": client_id,
                    }
                )
            else:
                super().send(client_id, request)

    monkeypatch.setattr(manager_module, "TdJson", RejectingTdJson)
    client = make_client(tmp_path)

    async def login():
        await wait_for(lambda: client.client_manager and client.client_id)
        client.client_manager._ClientManager__tdjson.updates.put(
            {
                "@type": "updateAuthorizationState",
                "authorization_state": {
                    "@type": "authorizationStateWaitTdlibParameters"
                },
                "@client_id": client.client_id,
            }
        )

    task = asyncio.create_task(login())
    with pytest.raises(AuthorizationError, match="API_ID_INVALID"):
        await asyncio.wait_for(client.start(), 3)
    await task
    assert not client.is_running


async def test_failed_get_me_does_not_crash_login(running, caplog):
    client, push = await running()

    async def get_me():
        return types.Error(code=500, message="get me failed")

    client.getMe = get_me
    push(
        {
            "@type": "updateAuthorizationState",
            "authorization_state": {"@type": "authorizationStateReady"},
        }
    )
    await wait_for(lambda: "get me failed" in caplog.text)
    await wait_for(lambda: not client._Client__tasks)
    assert "first_name" not in caplog.text


async def test_receiver_waits_for_a_busy_event_loop(running):
    client, push = await running()
    updates = client.client_manager._ClientManager__tdjson.updates
    push(*[{"@type": "updateFile"}] * 1000)
    time.sleep(0.2)  # noqa: ASYNC251 - block the event loop
    # TDLib keeps the updates which cannot be processed yet
    assert updates.qsize() >= 1000 - 32 * 4
    await wait_for(updates.empty)


async def test_receiver_thread_ends_with_the_manager(running):
    others = threading.enumerate()  # the real bot has its own receiver
    client, _ = await running()

    def is_receiving():
        return any(
            t.name == "ClientManager" and t not in others for t in threading.enumerate()
        )

    await wait_for(is_receiving)
    await client.stop()
    await wait_for(lambda: not is_receiving())


def test_process_exits_when_the_client_was_not_stopped(tmp_path):
    code = """
        import asyncio, sys
        sys.path.insert(0, "tests")
        from test_client_request_flow import OfflineTdJson, make_client, manager_module
        manager_module.TdJson = OfflineTdJson
        async def main():
            await make_client(sys.argv[1]).start(wait_login=False)
        asyncio.new_event_loop().run_until_complete(main())
        print("done")
    """
    result = subprocess.run(
        [sys.executable, "-c", textwrap.dedent(code), str(tmp_path)],
        capture_output=True,
        text=True,
        timeout=20,
        check=False,
    )
    assert "done" in result.stdout, result.stderr


def test_webapp_data_with_an_empty_value():
    secret_key = utils.create_webapp_secret_key("1:token")
    data = {"auth_date": str(int(time.time())), "query_id": "q", "start_param": ""}
    check = "\n".join(f"{key}={data[key]}" for key in sorted(data))
    data["hash"] = hmac.new(secret_key, check.encode(), hashlib.sha256).hexdigest()
    assert utils.parse_webapp_data(secret_key, urlencode(data))["start_param"] == ""
