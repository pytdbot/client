import asyncio
import logging

import pytest

from pytdbot import Client, types, utils
from pytdbot import client as client_module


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
