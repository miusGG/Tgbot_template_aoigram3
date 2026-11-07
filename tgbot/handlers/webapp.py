from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from tgbot.config import Config
from tgbot.keyboards.inline import webapp_keyboard

webapp_router = Router()


@webapp_router.message(Command("app"))
async def open_webapp(message: Message, config: Config) -> None:
    if message.chat.type != "private":
        await message.answer("Открой приложение в личном чате с ботом.")
        return
    if not config.web_on or not config.webapp.url:
        await message.answer("Приложение пока не подключено.")
        return
    await message.answer(
        "Приложение готово к запуску:", reply_markup=webapp_keyboard(config.webapp.url)
    )
