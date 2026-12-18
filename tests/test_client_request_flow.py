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
