import asyncio
import json
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock
from urllib.request import urlopen

import pytest

import bot as bot_module
from webapp import server as server_module

ROOT = Path(__file__).resolve().parent.parent


@pytest.mark.parametrize("web_on", [False, True])
def test_single_entry_point_selects_mode(config, monkeypatch, web_on):
    config.web_on = web_on
    bot = MagicMock()
    bot.__aenter__ = AsyncMock(return_value=bot)
    bot.__aexit__ = AsyncMock()
    dp = MagicMock()
    dp.start_polling = AsyncMock()
    run_web = AsyncMock()
    monkeypatch.setattr(bot_module, "load_config", lambda: config)
    monkeypatch.setattr(bot_module, "Bot", MagicMock(return_value=bot))
    monkeypatch.setattr(bot_module, "Dispatcher", MagicMock(return_value=dp))
    monkeypatch.setattr(bot_module, "on_startup", AsyncMock())
    monkeypatch.setattr(server_module, "run_with_web", run_web)

    asyncio.run(bot_module.main())

    if web_on:
        run_web.assert_awaited_once_with(dp, bot, config)
        dp.start_polling.assert_not_awaited()
    else:
        dp.start_polling.assert_awaited_once_with(bot, close_bot_session=False)
        run_web.assert_not_awaited()
    bot.__aexit__.assert_awaited_once()


def test_web_failure_stops_polling(config, monkeypatch):
    async def run():
        stopped = asyncio.Event()
        dp = MagicMock()

        async def poll(*args, **kwargs):
            await stopped.wait()

        async def stop():
            stopped.set()

        dp.start_polling = poll
        dp.stop_polling = AsyncMock(side_effect=stop)
        server = MagicMock()
        server.serve = AsyncMock(side_effect=SystemExit(1))
        monkeypatch.setattr(server_module, "WebServer", lambda _: server)
        with pytest.raises(RuntimeError, match="FastAPI не запущен"):
            await asyncio.wait_for(
                server_module.run_with_web(dp, MagicMock(), config), 2
            )
        dp.stop_polling.assert_awaited_once()
        assert server.should_exit is True

    asyncio.run(run())


def test_polling_stop_shuts_down_web(config, monkeypatch):
    async def run():
        server = MagicMock()
        server.should_exit = False
        exited = asyncio.Event()

        async def serve():
            while not server.should_exit:
                await asyncio.sleep(0)
            exited.set()

        server.serve = serve
        monkeypatch.setattr(server_module, "WebServer", lambda _: server)
        dp = MagicMock()
        dp.start_polling = AsyncMock()
        await asyncio.wait_for(server_module.run_with_web(dp, MagicMock(), config), 2)
        assert exited.is_set()

    asyncio.run(run())


@pytest.mark.skipif(sys.platform == "win32", reason="Проверка Unix SIGTERM")
@pytest.mark.parametrize("web_on", [False, True])
def test_real_process_start_and_stop(config, tmp_path, web_on):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    config_path = tmp_path / "cfg.json"
    config_path.write_text(
        json.dumps(
            {
                "main": {"BOT_TOKEN": config.tg_bot.token, "ADMINS": []},
                "WebOn": web_on,
                "webapp": {"HOST": "127.0.0.1", "PORT": port},
            }
        )
    )
    script = """
import asyncio
import runpy
import sys
from aiogram import Dispatcher
import tgbot.config

config = tgbot.config.load_config(sys.argv[1])
tgbot.config.load_config = lambda: config

async def offline_polling(self, *args, **kwargs):
    print("POLLING_READY", flush=True)
    await asyncio.Event().wait()

Dispatcher._polling = offline_polling
runpy.run_path("bot.py", run_name="__main__")
"""
    log_path = tmp_path / "process.log"
    with log_path.open("w") as log:
        process = subprocess.Popen(
            [sys.executable, "-c", script, str(config_path)],
            cwd=ROOT,
            stdout=log,
            stderr=log,
        )
        try:
            deadline = time.monotonic() + 15
            while time.monotonic() < deadline:
                assert process.poll() is None, log_path.read_text()
                logs = log_path.read_text()
                if "POLLING_READY" in logs and (
                    not web_on or "Uvicorn running on" in logs
                ):
                    break
                time.sleep(0.05)
            else:
                pytest.fail(f"Процесс не запустился: {log_path.read_text()}")

            if web_on:
                with urlopen(
                    f"http://127.0.0.1:{port}/api/health", timeout=3
                ) as response:
                    assert json.load(response) == {"status": "ok"}
            else:
                assert "Uvicorn running on" not in logs
            process.send_signal(signal.SIGTERM)
            assert process.wait(timeout=10) == 0, log_path.read_text()
        finally:
            if process.poll() is None:
                process.kill()
                process.wait(timeout=5)
