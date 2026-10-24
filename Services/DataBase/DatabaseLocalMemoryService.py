import asyncio
import time
from datetime import timedelta
from typing import Type, Callable, Coroutine, Union

from Infractructure import HelpMethods
from Services.DataBase.IDatabaseLocalService import IDatabaseLocalService


class DatabaseLocalMemoryService(IDatabaseLocalService):
    """In-process replacement for DatabaseLocalService (Redis). Data is lost on restart
    and is not shared between workers, so it is only suitable for a single process."""

    def __init__(self):
        self.__values: dict[str, tuple[str, float | None]] = {}
        self.channels: dict[str, list[Callable[[str], Coroutine[str, ..., None]]]] = {}

    async def initialize(self):
        pass

    async def disposable(self):
        self.__values.clear()
        self.channels.clear()

    async def set(self, key, value, life_time: Union[int, timedelta] = None):
        if isinstance(life_time, timedelta):
            life_time = life_time.total_seconds()

        expires_at = None if life_time is None else time.monotonic() + life_time
        # Values are stored as strings, the same way Redis returns them.
        self.__values[key] = (str(value), expires_at)

    async def get(self, key, type: Type[str | int | float | bool | dict]):
        if await self.is_exists(key) is False:
            return None

        value = self.__values[key][0]
        if type == dict:
            return HelpMethods.convert_text_to_dict(value)

        return type(value)

    async def is_exists(self, key) -> bool:
        if key not in self.__values:
            return False

        expires_at = self.__values[key][1]
        if expires_at is not None and expires_at <= time.monotonic():
            self.__values.pop(key)
            return False

        return True

    async def remove(self, key) -> bool:
        if await self.is_exists(key) is True:
            self.__values.pop(key)
            return True

        return False

    async def create_channel(self, name: str):
        if name not in self.channels:
            self.channels[name] = []

    async def publish(self, name_channel: str, message: str):
        for listener in list(self.channels.get(name_channel, [])):
            asyncio.create_task(listener(message))

    def subscribe_channel(self, name_channel: str, callback: Callable[[str], Coroutine[str, ..., None]]):
        if name_channel not in self.channels:
            self.channels[name_channel] = []

        if callback not in self.channels[name_channel]:
            self.channels[name_channel].append(callback)

    def unsubscribe_channel(self, name: str, callback: Callable[[str], Coroutine[str, ..., None]]):
        if name not in self.channels or callback not in self.channels[name]:
            return

        self.channels[name].remove(callback)

        if len(self.channels[name]) <= 0:
            self.channels.pop(name)
