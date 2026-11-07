from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

from texts import hello_text
from tgbot.config import Config
from tgbot.keyboards.inline import webapp_keyboard

user_router = Router()


@user_router.message(CommandStart())
async def user_start(message: Message, config: Config) -> None:
    text = hello_text(message.from_user.first_name if message.from_user else "друг")
    keyboard = (
        webapp_keyboard(config.webapp.url)
        if config.web_on and message.chat.type == "private"
        else None
    )
    await message.reply(text, reply_markup=keyboard)
