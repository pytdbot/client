import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from pytdbot import types
from pytdbot.utils import RETRY_AFTER_PREFEX


def test_error_is_falsy():
    err = types.Error(code=400, message="Bad Request")
    assert not err
    assert err.is_error
    assert err.code == 400
    assert err.message == "Bad Request"


def test_ok_is_truthy():
    ok = types.Ok()
    assert ok
    assert not ok.is_error
    assert ok.limited_seconds == 0


def test_received_results_have_the_same_truth():
    assert not types.Error.from_dict({"@type": "error", "code": 400, "message": "Bad"})
    assert types.Ok.from_dict({"@type": "ok"})


def test_limited_seconds_on_429():
    err = types.Error(code=429, message=f"{RETRY_AFTER_PREFEX}12")
    assert err.limited_seconds == 12


def test_limited_seconds_zero_when_not_429():
    err = types.Error(code=400, message=f"{RETRY_AFTER_PREFEX}12")
    assert err.limited_seconds == 0


def test_type_checkers_understand_the_short_check(tmp_path):
    ty = shutil.which("ty")
    if not ty:
        pytest.skip("ty is not installed")
    (tmp_path / "bot.py").write_text(
        "from pytdbot import Client\n\n\n"
        "async def title(client: Client):\n"
        "    chat = await client.getChat(chat_id=1)\n"
        "    if not chat:\n"
        "        return chat.message\n"
        "    return chat.title\n",
        encoding="utf-8",
    )
    done = subprocess.run(
        [ty, "check", "--python", sys.executable, "--project", str(tmp_path)]
        + ["--extra-search-path", str(Path(__file__).parents[1]), str(tmp_path)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert done.returncode == 0, done.stdout + done.stderr
