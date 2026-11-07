import asyncio
from datetime import UTC, datetime
from unittest.mock import AsyncMock

from aiogram import Bot, Dispatcher
from aiogram.types import Chat, Message, Update, User

from bot import register_global_middlewares
from tests.conftest import TEST_TOKEN
from texts import hello_text
from tgbot.handlers import routers_list
from tgbot.handlers.webapp import open_webapp


def test_commands_dispatch_with_config(config):
    async def run():
        dp = Dispatcher()
        dp.include_routers(*routers_list)
        register_global_middlewares(dp, config)
        async with Bot(TEST_TOKEN) as bot:
            bot.session.make_request = AsyncMock(return_value=True)
            for user_id, command, expected_calls in [
                (42, "/start", 2),
                (99, "/start", 1),
                (42, "/app", 1),
            ]:
                bot.session.make_request.reset_mock()
                update = Update(
                    update_id=user_id,
                    message=Message(
                        message_id=1,
                        date=datetime.now(UTC),
                        chat=Chat(id=user_id, type="private"),
                        from_user=User(id=user_id, is_bot=False, first_name="<Tester>"),
                        text=command,
                    ),
                )
                await dp.feed_update(bot, update)
                assert bot.session.make_request.await_count == expected_calls
                method = bot.session.make_request.call_args.args[1]
                assert (
                    method.reply_markup.inline_keyboard[0][0].web_app.url
                    == config.webapp.url
                )
        await dp.storage.close()

    asyncio.run(run())


def test_app_not_available_in_groups_or_when_disabled(config):
    async def run():
        message = AsyncMock()
        message.chat.type = "group"
        await open_webapp(message, config)
        assert "личном чате" in message.answer.call_args.args[0]
        message.chat.type = "private"
        config.webapp.url = ""
        await open_webapp(message, config)
        assert "пока не подключено" in message.answer.call_args.args[0]
        config.webapp.url = "https://example.com"
        config.web_on = False
        await open_webapp(message, config)
        assert "пока не подключено" in message.answer.call_args.args[0]

    asyncio.run(run())


def test_user_names_are_escaped_for_html():
    assert hello_text("<Admin> & User") == "Привет, &lt;Admin&gt; &amp; User!"
