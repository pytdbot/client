import asyncio
import logging
from queue import Empty, Queue
from types import SimpleNamespace

import pytest

from pytdbot import Client, ClientManager, types, utils
from pytdbot import client as client_module
from pytdbot import client_manager as manager_module


def make_client(tmp_path, **kwargs):
    client = Client(
        api_id=1,
        api_hash="offline",
        database_encryption_key="offline",
        files_directory=str(tmp_path),
        **kwargs,
    )
    client.loop = asyncio.get_running_loop()
    return client


def offline_transport(client, reply):
    async def send(request):
        result = await reply(request)
        if result is not None:
            await client.process_update(
                {**utils.obj_to_dict(result), "@extra": request["@extra"]}
            )

    client._Client__send = send


async def test_invoke_cleans_up_on_transport_failure_and_cancellation(tmp_path):
    client = make_client(tmp_path)

    async def fail(_):
        raise OSError("transport failed")

    offline_transport(client, fail)
    with pytest.raises(OSError, match="transport failed"):
        await client.invoke({"@type": "testCallEmpty"})
    assert not client._results

    request_sent = asyncio.Event()
    extra = None

    async def delay(request):
        nonlocal extra
        extra = request["@extra"]
        request_sent.set()

    offline_transport(client, delay)
    task = asyncio.create_task(client.invoke({"@type": "testCallEmpty"}))
    await request_sent.wait()
    task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await task
    assert not client._results
    await client.process_update({"@type": "ok", "@extra": extra})


async def test_invalid_reply_fails_waiting_caller(tmp_path):
    client = make_client(tmp_path)

    async def reply(_):
        return {"@type": "nonexistentTdType"}

    offline_transport(client, reply)
    with pytest.raises(AttributeError, match="NonexistentTdType"):
        await client.invoke({"@type": "testCallEmpty"})
    assert not client._results


async def test_debug_guard_skips_formatting_until_enabled(
    tmp_path, monkeypatch, caplog
):
    client = make_client(tmp_path)
    formatted = []
    dump = client_module.dumps

    def track(request, **kwargs):
        formatted.append(request["@type"])
        return dump(request, **kwargs)

    async def reply(_):
        return types.Ok()

    monkeypatch.setattr(client_module, "dumps", track)
    offline_transport(client, reply)
    with caplog.at_level(logging.WARNING, logger=client.logger.name):
        await client.invoke({"@type": "testCallEmpty"})
    assert not formatted

    with caplog.at_level(logging.DEBUG, logger=client.logger.name):
        await client.invoke({"@type": "testCallEmpty"})
    assert formatted == ["testCallEmpty"]
    assert "Sending:" in caplog.text


def message(message_id, *, chat_id=8, pending=False):
    return types.Message(
        chat_id=chat_id,
        id=message_id,
        sending_state=types.MessageSendingStatePending() if pending else None,
    )


async def complete(client, old_id, new_id, *, chat_id=8):
    await client.process_update(
        utils.obj_to_dict(
            types.UpdateMessageSendSucceeded(
                old_message_id=old_id, message=message(new_id, chat_id=chat_id)
            )
        )
    )
    await asyncio.sleep(0)


@pytest.mark.parametrize("early", [True, False])
async def test_send_completion_on_both_sides_of_response(tmp_path, early):
    client = make_client(tmp_path)
    sent = asyncio.Event()

    async def reply(request):
        assert request["@type"] == "sendMessage"
        if early:
            await complete(client, 7, 19)
        sent.set()
        return message(7, pending=True)

    offline_transport(client, reply)
    task = asyncio.create_task(
        client.sendMessageWithContent(8, types.InputMessageText())
    )
    await sent.wait()
    if not early:
        await asyncio.sleep(0)
        await complete(client, 7, 19)
    assert (await asyncio.wait_for(task, 1)).id == 19
    assert not client._Client__message_results
    assert not client._Client__pending_message_responses


async def test_album_mixes_early_late_and_immediate_results(tmp_path):
    client = make_client(tmp_path)
    sent = asyncio.Event()

    async def reply(request):
        assert request["@type"] == "sendMessageAlbum"
        await complete(client, 7, 19, chat_id=9)
        await complete(client, 7, 20)
        sent.set()
        return types.Messages(
            total_count=4,
            messages=[message(7, pending=True), message(25), message(9, pending=True)],
        )

    offline_transport(client, reply)
    task = asyncio.create_task(client.sendAlbum(8, []))
    await sent.wait()
    await asyncio.sleep(0)
    await complete(client, 9, 30)
    result = await asyncio.wait_for(task, 1)
    assert {item.id for item in result.messages} == {20, 25, 30}
    assert not client._Client__message_results


async def test_cancelled_album_removes_all_temporary_ids(tmp_path):
    client = make_client(tmp_path)
    sent = asyncio.Event()

    async def reply(_):
        sent.set()
        return types.Messages(
            total_count=2, messages=[message(7, pending=True), message(9, pending=True)]
        )

    offline_transport(client, reply)
    task = asyncio.create_task(client.sendAlbum(8, []))
    await sent.wait()
    assert len(client._Client__message_results) == 2
    task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await task
    assert not client._Client__message_results
    await complete(client, 7, 20)
    await complete(client, 9, 30)


async def test_send_failure_resolves_while_deletion_is_pending(tmp_path, monkeypatch):
    client = make_client(tmp_path)
    deleting = asyncio.Event()
    finish_delete = asyncio.Event()

    async def delete(**_):
        deleting.set()
        await finish_delete.wait()
        return types.Ok()

    async def reply(_):
        await client.process_update(
            utils.obj_to_dict(
                types.UpdateMessageSendFailed(
                    old_message_id=7,
                    message=message(19),
                    error=types.Error(code=400, message="send failed"),
                )
            )
        )
        await deleting.wait()
        return message(7, pending=True)

    monkeypatch.setattr(client, "deleteMessages", delete)
    offline_transport(client, reply)
    try:
        result = await asyncio.wait_for(
            client.sendMessageWithContent(8, types.InputMessageText()), 1
        )
        assert isinstance(result, types.Error)
        assert result.message == "send failed"
    finally:
        finish_delete.set()
        await asyncio.sleep(0)


async def test_full_update_queue_keeps_replies_and_internal_updates(tmp_path):
    client = make_client(tmp_path, queue_size=1)
    client._Client__is_queue_worker = True
    await client.process_update(
        {"@type": "updateFile", "file": {"@type": "file", "id": 1}}
    )

    async def reply(_):
        return types.Ok()

    offline_transport(client, reply)
    assert isinstance(await client.invoke({"@type": "testCallEmpty"}), types.Ok)
    await client.process_update(
        {
            "@type": "updateOption",
            "name": "test",
            "value": {"@type": "optionValueBoolean", "value": True},
        }
    )
    await asyncio.sleep(0)
    assert client.options["test"] is True
    assert client.queue.qsize() == 1
    assert client.queue.get_nowait().file.id == 1


async def test_unqueued_unhandled_update_does_not_decode(tmp_path, monkeypatch):
    client = make_client(tmp_path, workers=None)
    decoded = []
    received = []

    def decode(update, owner):
        decoded.append(update)
        return utils.dict_to_obj(update, owner)

    async def handler(_, update):
        received.append(update.file.id)

    monkeypatch.setattr(client_module, "dict_to_obj", decode)
    update = {"@type": "updateFile", "file": {"@type": "file", "id": 2}}
    await client.process_update(update)
    assert not decoded
    client.add_handler("updateFile", handler)
    await client.process_update(update)
    assert decoded == [update]
    assert received == [2]


@pytest.mark.parametrize("first_error", [False, True])
@pytest.mark.parametrize(
    "helper, arguments, edit_method",
    [
        ("editTextMessage", {"text": "hello"}, "editMessageText"),
        ("editRichMessage", {"markdown": "hello"}, "editMessageText"),
        (
            "editMessageWithContent",
            {"content": types.InputMessagePhoto()},
            "editMessageMedia",
        ),
    ],
)
async def test_edit_loads_message_only_after_cache_miss(
    tmp_path, first_error, helper, arguments, edit_method
):
    client = make_client(tmp_path)
    requests = []

    async def reply(request):
        requests.append((request["@type"], request["@extra"]["id"]))
        if first_error and len(requests) == 1:
            return types.Error(code=400, message="Message not found")
        return message(7)

    offline_transport(client, reply)
    result = await getattr(client, helper)(chat_id=8, message_id=7, **arguments)
    assert result.id == 7
    assert [method for method, _ in requests] == (
        [edit_method, "getMessage", edit_method] if first_error else [edit_method]
    )
    assert len({request_id for _, request_id in requests}) == len(requests)


@pytest.mark.parametrize(
    "helper, arguments",
    [
        ("editTextMessage", {"text": "hello"}),
        ("editRichMessage", {"markdown": "hello"}),
    ],
)
async def test_ephemeral_edits_use_the_ephemeral_id(tmp_path, helper, arguments):
    client = make_client(tmp_path)

    async def reply(request):
        assert request["@type"] == "editEphemeralMessage"
        assert request["ephemeral_message_id"] == 9
        return types.Ok()

    offline_transport(client, reply)
    result = await getattr(client, helper)(
        chat_id=8, ephemeral_message_id=9, **arguments
    )
    assert isinstance(result, types.Ok)


async def test_parse_text_uses_local_execute_only_for_short_local_requests(tmp_path):
    client = make_client(tmp_path, workers=None)
    executed, sent = [], []

    def execute(request):
        executed.append(request)
        return {"@type": "formattedText", "text": "sync"}

    async def reply(request):
        sent.append(request)
        return types.FormattedText(text="async")

    client.client_manager = SimpleNamespace(is_running=True, _execute=execute)
    client.is_running = True
    offline_transport(client, reply)
    parsed = await client.parseText("<b>test</b>")
    assert parsed.text == "sync"
    assert len(executed) == 1
    assert executed[0]["parse_mode"] == {"@type": "textParseModeHTML"}
    assert (await client.parseText("x" * 4097)).text == "async"
    client.is_nats = True
    assert (await client.parseText("x")).text == "async"
    assert len(sent) == 2


class OfflineTdJson:
    version = types.TDLIB_VERSION

    def __init__(self, *_):
        self.updates = Queue()
        self.client_id = 0

    def create_client_id(self):
        self.client_id += 1
        return self.client_id

    def send(self, client_id, request):
        assert client_id > 0
        if request["@type"] == "testCallEmpty":
            return
        self.updates.put(
            {"@client_id": client_id, "@type": "ok", "@extra": request["@extra"]}
        )
        if request["@type"] == "close":
            self.updates.put(
                {
                    "@client_id": client_id,
                    "@type": "updateAuthorizationState",
                    "authorization_state": {"@type": "authorizationStateClosed"},
                }
            )

    def receive(self, timeout):
        try:
            return self.updates.get(timeout=timeout)
        except Empty:
            return None


async def test_empty_manager_batches_and_closes_with_replies_routed(
    tmp_path, monkeypatch
):
    monkeypatch.setattr(manager_module, "TdJson", OfflineTdJson)
    manager = ClientManager()
    await manager.start()
    await manager.start()

    client = make_client(tmp_path, workers=None)
    await manager.add_client(client, start_client=True)
    transport = manager._ClientManager__tdjson
    transport.updates.put({"@type": "error", "message": "missing client ID"})
    transport.updates.put({"@client_id": [], "@type": "invalid"})
    for _ in range(40):
        transport.updates.put({"@type": "updateFile", "@client_id": client.client_id})
    assert isinstance(
        await asyncio.wait_for(client.getOption(name="version"), 1), types.Ok
    )

    pending = asyncio.create_task(client.invoke({"@type": "testCallEmpty"}))
    await asyncio.sleep(0)
    assert client._results

    await asyncio.wait_for(
        asyncio.gather(manager.close(close_all_clients=True), manager.close()), 1
    )
    with pytest.raises(asyncio.CancelledError):
        await pending
    assert not manager.is_running
    assert not client.is_running
    assert client.authorization_state == "authorizationStateClosed"
    assert client.client_manager is None


async def test_owned_manager_can_close_its_client(tmp_path, monkeypatch):
    monkeypatch.setattr(manager_module, "TdJson", OfflineTdJson)
    client = make_client(tmp_path)
    await client.start(wait_login=False)
    manager = client.client_manager
    assert await asyncio.wait_for(manager.close(close_all_clients=True), 1)
    assert client.client_manager is None
    assert not client.is_running
    await asyncio.wait_for(client.queue.join(), 1)


async def test_queued_update_still_sees_handler_registered_before_dispatch(tmp_path):
    client = make_client(tmp_path, queue_size=1)
    client.is_running = True
    client._Client__is_queue_worker = True
    received = []

    async def handler(_, update):
        received.append(update.file.id)

    await client.process_update(
        {"@type": "updateFile", "file": {"@type": "file", "id": 4}}
    )
    client.add_handler("updateFile", handler)
    worker = asyncio.create_task(client._queue_update_worker())
    try:
        await asyncio.wait_for(client.queue.join(), 1)
        assert received == [4]
    finally:
        worker.cancel()
        await asyncio.gather(worker, return_exceptions=True)


async def test_nats_uses_transport_for_parse_and_cancels_requests_on_shutdown(tmp_path):
    client = make_client(tmp_path, nats_url="nats://offline")
    client.is_running = True
    client._Client__closed_event = asyncio.Event()
    client._Client__idle_event = asyncio.Event()
    sent = []
    waiting = asyncio.Event()

    class Broker:
        closed = False

        async def request(self, subject, data, *, timeout):
            request = utils.json_loads(data)
            method = request["@type"]
            sent.append(method)
            if method == "testCallEmpty":
                waiting.set()
                await asyncio.Future()
            assert method == "parseTextEntities"
            result = {"@type": "formattedText", "text": "NATS"}
            return SimpleNamespace(
                data=utils.json_dumps({**result, "@extra": request["@extra"]})
            )

        async def close(self):
            self.closed = True

    broker = Broker()
    client._Client__nc = broker
    parsed = await asyncio.wait_for(client.parseText("<b>NATS</b>"), 1)
    assert parsed.text == "NATS"
    pending = asyncio.create_task(client.invoke({"@type": "testCallEmpty"}))
    await waiting.wait()
    assert await asyncio.wait_for(client.stop(), 1)
    with pytest.raises(asyncio.CancelledError):
        await pending
    assert broker.closed
    assert sent == ["parseTextEntities", "testCallEmpty"]
    assert not client._results


async def test_native_closed_update_stops_owned_client(tmp_path, monkeypatch):
    monkeypatch.setattr(manager_module, "TdJson", OfflineTdJson)
    client = make_client(tmp_path)
    await client.start(wait_login=False)
    assert isinstance(await asyncio.wait_for(client.close(), 1), types.Ok)
    await asyncio.wait_for(client.idle(), 1)
    assert not client.is_running
    assert client.client_manager is None


async def test_stop_can_finish_when_closed_update_precedes_the_reply(tmp_path):
    client = make_client(tmp_path)
    client.is_running = True

    async def reply(request):
        assert request["@type"] == "close"
        await client.process_update(
            {
                "@type": "updateAuthorizationState",
                "authorization_state": {"@type": "authorizationStateClosed"},
            }
        )

    offline_transport(client, reply)
    assert await asyncio.wait_for(client.stop(), 1)
    assert not client._results
