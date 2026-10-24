from aiogram import Bot
from aiogram.types import BotCommand

from Infractructure.Handler.HandlerServerAbstract import HandlerTelegramAbstract

class BotCommandHandler(HandlerTelegramAbstract):
    async def build(self, bot: Bot):
        self.__bot = bot

    async def initialize(self):
        commands = [
            BotCommand(command='/menu', description='Главное меню')
        ]

        await self.__bot.set_my_commands(commands)