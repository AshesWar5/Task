from abc import abstractmethod, ABC
from typing import Type

from Logics.Network.IEventNetwork import IEventNetwork
from Logics.Network.IResponseNetwork import IResponseNetwork


class IHttpController(ABC):
    @abstractmethod
    async def post(self, url: str, event: IEventNetwork,
                   response: Type[IResponseNetwork]) -> IResponseNetwork:
        raise NotImplementedError

    @abstractmethod
    async def get(self, url: str, event_name: str, response: Type[IResponseNetwork]) -> IResponseNetwork:
        raise NotImplementedError