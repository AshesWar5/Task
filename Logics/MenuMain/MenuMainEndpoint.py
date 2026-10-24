from aiogram.filters import Command

from Infractructure.Endpoint.EndpointServerAbstract import EndpointTelegramAbstract
from Logics.FiltersCommonBot.UserCheckRoleFilter import UserCheckRoleFilter
from Logics.MenuMain.MenuMainHandler import MenuMainHandler
from Logics.Telegram.TelegramConfig import TelegramCommandConfig
from Logics.User.UserRoleType import UserRoleType


class MenuMainEndpoint(EndpointTelegramAbstract):
    async def build(self, handler: MenuMainHandler):
        self.handler = handler

    async def initialize(self):
        self.router.message.register(self.handler.show_menu,
                                     Command(commands=[TelegramCommandConfig.menu_main]),
                                     UserCheckRoleFilter(UserRoleType.USER))
