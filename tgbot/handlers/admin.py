from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

from texts import hello_text
from tgbot.config import Config
from tgbot.filters.admin import AdminFilter
from tgbot.keyboards.inline import webapp_keyboard

admin_router = Router()
admin_router.message.filter(AdminFilter())


@admin_router.message(CommandStart())
async def admin_start(message: Message, config: Config) -> None:
    await message.reply("[Only for Admins] Admin Mode: On")
    text = hello_text(message.from_user.first_name)
    keyboard = (
        webapp_keyboard(config.webapp.url)
        if config.web_on and message.chat.type == "private"
        else None
    )
    await message.reply(text, reply_markup=keyboard)
