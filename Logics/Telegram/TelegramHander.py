from aiogram import Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.fsm.storage.redis import RedisStorage

from Infractructure.Handler.HandlerServerAbstract import HandlerServerAbstract
from Logics.MiddlewaresCommon.AntiFloodMiddleware import AntiFloodMiddleware
from Logics.MiddlewaresCommon.DataForwardBotMiddleware import DataForwardBotMiddleware
from Logics.Network.Http.ApiConfig import ApiConfig
from Logics.Network.INetworkConnection import INetworkController
from Logics.Telegram.TelegramConfig import TelegramConfig
from Logics.Telegram.TelegramModels import TelegramMessageConfig
from Services.DataBase.DatabaseConfig import DatabaseConfig
from Services.DataBase.IDatabaseFactory import IDatabaseFactory
from Services.DataBase.IDatabaseLocalService import IDatabaseLocalService
from Services.Logger.ILoggerService import ILoggerService


class TelegramHandler(HandlerServerAbstract):
    def __init__(self, logger: ILoggerService, database_factory: IDatabaseFactory,
                 network: INetworkController, telegram_config: TelegramConfig,
                 telegram_message_config: TelegramMessageConfig,
                 db_config: DatabaseConfig, api_config: ApiConfig,
                 db_local: IDatabaseLocalService):
        super().__init__(logger, api_config, database_factory, network)
        self.telegram_message_config = telegram_message_config
        self.telegram_config = telegram_config
        self.db_config = db_config
        self.__db_local = db_local

        self.main()

    async def disposable(self):
        await self.dp.storage.close()
        await self.bot.session.close()

    def register_all_middlewares(self, dp):
        dp.update.outer_middleware(DataForwardBotMiddleware())
        dp.message.outer_middleware(AntiFloodMiddleware(self.__db_local, 2, 'message'))
        dp.callback_query.outer_middleware(AntiFloodMiddleware(self.__db_local, 1, 'callback'))

    def register_all_filters(self, dp):
        dp.message.filter(F.chat.type == 'private')

    def main(self):
        self.logger.info("Starting bot")

        if self.db_config.use_redis is True:
            storage = RedisStorage.from_url(f"redis://{self.db_config.host_redis}:"
                                            f"{self.db_config.port_redis}/{self.db_config.id_db_redis}")
        else:
            storage = MemoryStorage()
        self.bot = Bot(token=self.telegram_config.token, default=DefaultBotProperties(parse_mode='HTML'))
        self.dp = Dispatcher(storage=storage)

        self.register_all_middlewares(self.dp)
        self.register_all_filters(self.dp)

