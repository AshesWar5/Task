from Infractructure.IBuildClass import IBuildClass
from Infractructure.IDisposable import IDisposable
from Infractructure.IInitialize import IInitialize
from Logics.Keyboard.KeyboardFactory import IKeyboardFactory
from Logics.Network.Http.ApiConfig import ApiConfig
from Logics.Network.INetworkConnection import INetworkController
from Services.DataBase.IDatabaseFactory import IDatabaseFactory
from Services.Logger.ILoggerLogVariants import ILoggerDebug, ILoggerError, ILoggerCritical, ILoggerWarning, ILoggerLog
from Services.Logger.ILoggerService import ILoggerService


class IHandlerAbstract(IInitialize, IDisposable, IBuildClass, ILoggerDebug, ILoggerError,
                      ILoggerCritical, ILoggerWarning, ILoggerLog):
    def __init__(self, logger: ILoggerService, api_config: ApiConfig):
        self.__prefix_handler = self.__class__.__name__
        self.__prefix_handler_error = f'{self.__prefix_handler} -> error ->'
        self.logger = logger
        self.api_config = api_config

    def debug(self, message: object):
        self.logger.debug(f'{self.__prefix_handler} {message}')

    def info(self, message: object):
        self.logger.info(f'{self.__prefix_handler} {message}')

    def error(self, message: object):
        self.logger.error(f'{self.__prefix_handler_error} {message}')

    def warning(self, message: object):
        self.logger.warning(f'{self.__prefix_handler_error} {message}')

    def critical(self, message: object, *args):
        self.logger.critical(f'{self.__prefix_handler_error} {message}', *args)

class HandlerAbstract(IHandlerAbstract):
    def __init__(self, logger: ILoggerService, api_config: ApiConfig,
                 database_factory: IDatabaseFactory, network: INetworkController):
        super().__init__(logger, api_config)
        self.databaseFactory = database_factory
        self.network = network

    async def build(self, **kwargs):
        pass

    async def initialize(self):
        pass

    async def disposable(self):
        pass

class HandlerServerAbstract(HandlerAbstract):
    pass

class HandlerTelegramAbstract(HandlerAbstract):
    def __init__(self, logger: ILoggerService, api_config: ApiConfig, database_factory: IDatabaseFactory,
                 network: INetworkController, keyboard_factory: IKeyboardFactory):
        super().__init__(logger, api_config, database_factory, network)
        self.keyboard_factory = keyboard_factory

