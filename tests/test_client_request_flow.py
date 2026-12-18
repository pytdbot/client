import asyncio
import logging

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
