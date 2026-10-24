from aiogram.filters import Command

from Infractructure.Endpoint.EndpointServerAbstract import EndpointTelegramAbstract
from Logics.Telegram.TelegramConfig import TelegramCommandConfig
from Logics.Welcome.WelcomeHandler import WelcomeHandler


class WelcomeEndpoint(EndpointTelegramAbstract):
    async def build(self, handler: WelcomeHandler):
        self.handler = handler

    async def initialize(self):
        self.router.message.register(self.handler.start,
                                     Command(commands=[TelegramCommandConfig.start]))
