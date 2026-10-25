from aiogram import Dispatcher
from fastapi import APIRouter

from Infractructure.Bind import Bind
from Infractructure.Config import ServerConfig
from Logics.Goal.GoalEndpoint import GoalEndpoint
from Logics.Goal.GoalHandler import GoalHandler
from Logics.MenuMain.MenuMainHandler import MenuMainHandler
from Logics.MenuMain.MenuMainEndpoint import MenuMainEndpoint
from Logics.Network.INetworkConnection import INetworkController
from Logics.Network.WebSocket.WebSocketEndpoint import WebSocketEndpoint
from Logics.Task.TaskEndpoint import TaskEndpoint
from Logics.Task.TaskHandler import TaskHandler
from Logics.Telegram.TelegramEndpoint import TelegramEndpoint
from Logics.Telegram.TelegramHander import TelegramHandler
from Logics.User.UserServerHandler import UserServerHandler
from Logics.Welcome.WelcomeEndpoint import WelcomeEndpoint
from Logics.Welcome.WelcomeHandler import WelcomeHandler
from Services.Logger.ILoggerService import ILoggerService


class EndpointBind(Bind):
    def __init__(self, router: APIRouter, logger: ILoggerService, server_config: ServerConfig,
                 network: INetworkController, telegram_handler: TelegramHandler, dp: Dispatcher,
                 welcome_handler: WelcomeHandler, menu_main_handler: MenuMainHandler, goal_handler: GoalHandler,
                 task_handler: TaskHandler, user_handler: UserServerHandler):
        Bind.__init__(self)

        self.__bind_server_endpoints(router, logger, network)
        self.__bind_bot_endpoints(router, logger, telegram_handler, server_config, dp, welcome_handler,
                                  menu_main_handler, goal_handler, task_handler, user_handler)

    def __bind_server_endpoints(self, router: APIRouter, logger: ILoggerService,
                                network: INetworkController):
        self.websocket = WebSocketEndpoint(router, logger)

        self.add(self.websocket, handler=network)

    def __bind_bot_endpoints(self, router: APIRouter, logger: ILoggerService, telegram_handler: TelegramHandler,
                             server_config: ServerConfig, dp: Dispatcher, welcome_handler: WelcomeHandler,
                             menu_main_handler: MenuMainHandler, goal_handler: GoalHandler,
                             task_handler: TaskHandler, user_handler: UserServerHandler):
        self.telegram = TelegramEndpoint(router, logger)
        self.welcome = WelcomeEndpoint(dp, logger)
        self.menu_main = MenuMainEndpoint(dp, logger)
        self.goal = GoalEndpoint(dp, logger)
        self.task = TaskEndpoint(dp, logger)

        self.add(self.telegram, handler=telegram_handler, server_config=server_config,
                 bot=telegram_handler.bot, dp=telegram_handler.dp)
        self.add(self.welcome, handler=welcome_handler)
        self.add(self.menu_main, handler=menu_main_handler, user_handler=user_handler)
        self.add(self.goal, handler=goal_handler, user_handler=user_handler)
        self.add(self.task, handler=task_handler, user_handler=user_handler)
