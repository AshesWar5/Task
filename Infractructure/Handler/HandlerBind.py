from Infractructure.Bind import Bind
from Infractructure.Config import ServerConfig
from Logics.BotCommand.BotCommandHandler import BotCommandHandler
from Logics.Goal.GoalHandler import GoalHandler
from Logics.Goal.GoalServerHandler import GoalServerHandler
from Logics.Keyboard.KeyboardFactory import IKeyboardFactory
from Logics.MenuMain.MenuMainHandler import MenuMainHandler
from Logics.Network.Http.ApiConfig import ApiConfig
from Logics.Network.INetworkConnection import INetworkController
from Logics.Notification.NotificationHandler import NotificationHandler
from Logics.Task.TaskHandler import TaskHandler
from Logics.Task.TaskServerHandler import TaskServerHandler
from Logics.Telegram.TelegramConfig import TelegramConfig
from Logics.Telegram.TelegramHander import TelegramHandler
from Logics.Telegram.TelegramModels import TelegramMessageConfig
from Logics.User.UserServerHandler import UserServerHandler
from Logics.Welcome.WelcomeHandler import WelcomeHandler
from Services.DataBase.DatabaseConfig import DatabaseConfig
from Services.DataBase.IDatabaseFactory import IDatabaseFactory
from Services.DataBase.IDatabaseLocalService import IDatabaseLocalService
from Services.Logger.ILoggerService import ILoggerService


class HandlerBind(Bind):
    def __init__(self, logger: ILoggerService, database_factory: IDatabaseFactory,
                 server_config: ServerConfig, network: INetworkController,
                 database_local: IDatabaseLocalService, telegram_message_config: TelegramMessageConfig,
                 telegram_config: TelegramConfig, keyboard_factory: IKeyboardFactory,
                 db_config: DatabaseConfig, api_config: ApiConfig):
        Bind.__init__(self)

        # Created before the bot handlers: they receive it in build().
        self.user = UserServerHandler(logger, api_config, database_factory, network)
        self.goal_server = GoalServerHandler(logger, api_config, database_factory, network)
        self.task_server = TaskServerHandler(logger, api_config, database_factory, network)

        self.__bind_bot_handlers(logger, database_factory, network, telegram_message_config, telegram_config,
                                 keyboard_factory, server_config, db_config, api_config, database_local)
        self.__bind_server_handlers(logger, database_factory, network, api_config)

    def __bind_server_handlers(self, logger: ILoggerService, database_factory: IDatabaseFactory,
                               network: INetworkController, api_config: ApiConfig):
        self.notification = NotificationHandler(logger, api_config, database_factory, network)

        self.add(self.notification, bot=self.telegram.bot)
        self.add(self.user)
        self.add(self.goal_server)
        self.add(self.task_server)

    def __bind_bot_handlers(self, logger: ILoggerService, database_factory: IDatabaseFactory,
                            network: INetworkController, telegram_message_config: TelegramMessageConfig,
                            telegram_config: TelegramConfig, keyboard_factory: IKeyboardFactory,
                            server_config: ServerConfig, db_config: DatabaseConfig, api_config: ApiConfig,
                            database_local: IDatabaseLocalService):
        self.telegram = TelegramHandler(logger, database_factory, network, telegram_config, telegram_message_config,
                                        db_config, api_config, database_local)
        self.welcome = WelcomeHandler(logger, api_config, database_factory, network, keyboard_factory)
        self.menu_main = MenuMainHandler(logger, api_config, database_factory, network, keyboard_factory)
        self.goal = GoalHandler(logger, api_config, database_factory, network, keyboard_factory)
        self.task = TaskHandler(logger, api_config, database_factory, network, keyboard_factory)
        self.bot_commands = BotCommandHandler(logger, api_config, database_factory, network, keyboard_factory)

        self.add(self.telegram)
        self.add(self.welcome, name_project=server_config.name_project, user_handler=self.user,
                 menu_main_handler=self.menu_main)
        self.add(self.menu_main)
        self.add(self.goal, goal_handler=self.goal_server)
        self.add(self.task, task_handler=self.task_server, goal_handler=self.goal_server, user_handler=self.user)
        self.add(self.bot_commands, bot=self.telegram.bot)
