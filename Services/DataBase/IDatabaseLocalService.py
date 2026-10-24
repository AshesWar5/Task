from abc import abstractmethod
from datetime import timedelta
from typing import Type, Callable, Coroutine, Union

from Infractructure.IDisposable import IDisposable
from Infractructure.IInitialize import IInitialize


class IDatabaseLocalService(IInitialize, IDisposable):
    @abstractmethod
    async def set(self, key, value, life_time:Union[int, timedelta]=None):
        raise NotImplementedError

    @abstractmethod
    async def get(self, key, type: Type[str | int | float | bool]):
        raise NotImplementedError

    @abstractmethod
    async def is_exists(self, key) -> bool:
        raise NotImplementedError

    @abstractmethod
    async def remove(self, key) -> bool:
        raise NotImplementedError

    @abstractmethod
    async def create_channel(self, name: str):
        raise NotImplementedError

    @abstractmethod
    async def publish(self, name_channel: str, message: str):
        raise NotImplementedError

    def subscribe_channel(self, name_channel: str, callback: Callable[[str], Coroutine[str, ..., None]]):
        raise NotImplementedError

    @abstractmethod
    def unsubscribe_channel(self, name: str, callback: Callable[[str], Coroutine[str, ..., None]]):
        raise NotImplementedError
