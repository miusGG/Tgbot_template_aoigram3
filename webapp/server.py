import asyncio
from contextlib import nullcontext, suppress

import uvicorn
from aiogram import Bot, Dispatcher

from tgbot.config import Config
from webapp.main import create_app


class WebServer(uvicorn.Server):
    def capture_signals(self):
        # Сигналы остановки обрабатывает polling aiogram.
        return nullcontext()


async def serve(server: uvicorn.Server) -> None:
    try:
        await server.serve()
    except SystemExit as exc:
        raise RuntimeError(
            "FastAPI не запущен: проверь HOST и PORT в cfg.json."
        ) from exc


async def run_with_web(dp: Dispatcher, bot: Bot, config: Config) -> None:
    server = WebServer(
        uvicorn.Config(
            create_app(config),
            host=config.webapp.host,
            port=config.webapp.port,
            log_config=None,
            timeout_graceful_shutdown=5,
        )
    )
    polling = asyncio.create_task(dp.start_polling(bot, close_bot_session=False))
    web = asyncio.create_task(serve(server))
    try:
        done, _ = await asyncio.wait(
            {polling, web}, return_when=asyncio.FIRST_COMPLETED
        )
        for task in done:
            task.result()
    finally:
        server.should_exit = True
        if not polling.done():
            with suppress(RuntimeError):
                await dp.stop_polling()
        await asyncio.gather(polling, web, return_exceptions=True)
