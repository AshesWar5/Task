import asyncio
from datetime import timedelta
from typing import Type, Callable, Coroutine, Union

import redis
from redis.asyncio import Redis
from redis.asyncio.client import PubSub

from Infractructure import HelpMethods
from Services.DataBase.DatabaseConfig import DatabaseConfig
from Services.DataBase.IDatabaseLocalService import IDatabaseLocalService


class DatabaseLocalService(IDatabaseLocalService):
    def __init__(self, db_config: DatabaseConfig):
        self.db_config = db_config
        self.redis: Redis | None = None
        self.pub_sub: PubSub | None = None
        self.channels: dict[str, list[Callable[[str], Coroutine[str, ..., None]]]] = {}
        self.is_listener_start = False
        self.__max_count_try_reconnect = 10
        self.__delay_next_reconnect = 3
        self.__is_try_reconnect = False

    async def initialize(self):
        await self.__initialize_db()
        # await self.__listener_channel__()

    async def disposable(self):
        await self.pub_sub.unsubscribe()
        await self.__stop_db()

    async def set(self, key, value, life_time:Union[int, timedelta]=None):
        if isinstance(value, dict):
            value = str(value)

        await self.redis.set(key, value, life_time)

    async def get(self, key, type: Type[str | int | float | bool | dict]):
        value = await self.redis.get(key)
        if value is None:
            return None

        if isinstance(value, bytes):
            value = value.decode("utf-8")

        if type == dict:
            value = HelpMethods.convert_text_to_dict(value)
            return value

        return type(value)

    async def is_exists(self, key) -> bool:
        return await self.redis.exists(key) > 0

    async def remove(self, key) -> bool:
        if await self.is_exists(key) is True:
            await self.redis.delete(key)
            return True

        return False

    async def create_channel(self, name: str):
        if self.pub_sub is None:
            self.pub_sub = self.redis.pubsub()

        await self.pub_sub.subscribe(name)

        if self.is_listener_start is False:
            self.is_listener_start = True
            asyncio.create_task(self.__listener_channel())

    async def publish(self, name_channel: str, message: str):
        await self.redis.publish(name_channel, message)

    def subscribe_channel(self, name_channel: str, callback: Callable[[str], Coroutine[str, ..., None]]):
        if name_channel is not self.channels:
            self.channels[name_channel] = []

        self.channels[name_channel].append(callback)

    def unsubscribe_channel(self, name: str, callback: Callable[[str], Coroutine[str, ..., None]]):
        if name is not self.channels:
            return

        self.channels[name].remove(callback)

        if len(self.channels[name]) <= 0:
            self.channels.pop(name)

            if len(self.channels) <= 0:
                self.channels.clear()

    async def __listener_channel(self):
        try:
            async for message in self.pub_sub.listen():
                if message['type'] == 'message':
                    channel_name = message['channel'].decode()
                    data = message['data'].decode()
                    #print(f"Received message on channel {channel_name}: {data}")
                    for listener in self.channels[channel_name]:
                        await listener(data)
        except:
            if self.__is_try_reconnect is False:
                is_result = await self.__check_redis_connection()
                if is_result is True:
                    asyncio.create_task(self.__listener_channel())

    async def __initialize_db(self):
        if self.__is_try_reconnect is True:
            return

        current_count_reconnect = 0
        self.__is_try_reconnect = True

        while current_count_reconnect <= self.__max_count_try_reconnect:
            try:
                self.redis = await Redis(host=self.db_config.host_redis, port=self.db_config.port_redis,
                                         db=self.db_config.id_db_redis,
                                         decode_responses=True)
                is_result: bool = await self.redis.ping()
                if is_result is True:
                    print('REDIS CONNECTED!')
                    self.__is_try_reconnect = False
                    break
                else:
                    print('REDIS NOT CONNECTED! NEW TRY RECONNECT.')
                    current_count_reconnect += 1
                    if current_count_reconnect >= self.__max_count_try_reconnect:
                        raise Exception('REDIS NOT CONNECTED!')

                    await asyncio.sleep(self.__delay_next_reconnect)
            except:
                print('REDIS NOT CONNECTED! NEW TRY RECONNECT.')
                current_count_reconnect += 1
                if current_count_reconnect >= self.__max_count_try_reconnect:
                    raise Exception('REDIS NOT CONNECTED!')

                await asyncio.sleep(self.__delay_next_reconnect)

    async def __stop_db(self):
        await self.redis.close()

    async def __check_redis_connection(self, is_reconnect=True) -> bool:
        if self.__is_try_reconnect is True:
            return False

        try:
            is_result: bool = await self.redis.ping()
            if is_reconnect is True:
                if is_result is False:
                    await self.__initialize_db()

                is_result: bool = await self.redis.ping()
                if is_result is False:
                    print("-------------Connection REDIS Error---------------------")
                    return False

                return True

            return is_result
        except (redis.ConnectionError, redis.TimeoutError):
            if is_reconnect is True:
                await self.__initialize_db()
                is_result: bool = await self.redis.ping()
                if is_result is False:
                    print("-------------Connection REDIS Error---------------------")
                    return False
                return True

            return False