from abc import abstractmethod
from typing import Type, TypeVar

from starlette.websockets import WebSocket

from Infractructure.IBuildClass import IBuildClass
from Logics.FireEvent.FireEvent import FireEvent
from Logics.Network.IEventNetwork import IEventNetwork
from Logics.Network.IResponseNetwork import IResponseNetwork


class INetworkController(IBuildClass):
    TResponse = TypeVar("TResponse", bound=IResponseNetwork)

    event_change_status_connection_user: FireEvent

    @abstractmethod
    async def accept(self,user_id: int, websocket: WebSocket):
        raise NotImplementedError

    @abstractmethod
    async def disconnect(self,user_id: int, websocket: WebSocket):
        raise NotImplementedError

    @abstractmethod
    async def send_data_user(self, user_id: int, data: IResponseNetwork) -> bool:
        raise NotImplementedError

    @abstractmethod
    async def send_data_all_user(self, data: IResponseNetwork) -> bool:
        raise NotImplementedError

    @abstractmethod
    async def send_data_defined_users(self, data: IResponseNetwork,
                                      id_users: list[int]) -> bool:
        raise NotImplementedError

    @abstractmethod
    async def send_data_all_users_except(self, data: IResponseNetwork,
                                         id_users: list[int]) -> bool:
        raise NotImplementedError

    async def post(self, url: str, event: IEventNetwork,
                   response: Type[TResponse]) -> TResponse:
        raise NotImplementedError

    async def get(self, url: str, event: Type[IEventNetwork],
                  response: Type[TResponse]) -> TResponse:
        raise NotImplementedError
