import time
from datetime import timedelta
from typing import Callable, Dict, Any, Awaitable

from aiogram import BaseMiddleware
from aiogram.types import Update, User

from Services.DataBase.IDatabaseLocalService import IDatabaseLocalService

class AntiFloodMiddleware(BaseMiddleware):
    def __init__(self, db_local: IDatabaseLocalService, rate_limit: int):
        self.__db_local = db_local
        self.__rate_limit = rate_limit
        self.__db_key = 'antiflood:'

    async def __call__(self, handler: Callable[[Update, Dict[str, Any]], Awaitable[Any]], event: Update,
                       data: Dict[str, Any]) -> Any:
        user: User = data['event_from_user']
        key = f'{self.__db_key}{user.id}'
        current_time = int(time.time())

        result_is_exist = await self.__db_local.is_exists(key)
        if result_is_exist is True:
            last_time: int = await self.__db_local.get(key, int)

            if current_time - last_time < self.__rate_limit:
                return False

        await self.__db_local.set(key, int(current_time), timedelta(seconds=self.__rate_limit))
        return await handler(event, data)
