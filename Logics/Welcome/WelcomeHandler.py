from aiogram.types import Message

from Infractructure.Handler.HandlerServerAbstract import HandlerTelegramAbstract
from Logics.Telegram.TelegramConfig import TelegramCommandConfig


class WelcomeHandler(HandlerTelegramAbstract):
    async def build(self, name_project: str):
        self.name_project = name_project

    async def start(self, message: Message):
        await message.answer(f"Привет, <b>{message.from_user.first_name}!</b>\n\n"
                             f"<i>Нажмите на /{TelegramCommandConfig.menu_main}, чтобы открыть главное меню.</i>")
