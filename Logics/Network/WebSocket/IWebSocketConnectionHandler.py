from abc import abstractmethod

from starlette.websockets import WebSocket

from Infractructure.IBuildClass import IBuildClass
from Logics.FireEvent.FireEvent import FireEvent


class IWebSocketConnectionHandler(IBuildClass):
    async def build(self, **kwargs):
        self.connections: dict[int, WebSocket] = {}
        self.event_change_status_connection_user = FireEvent()

    @abstractmethod
    async def accept(self, user_id: int, websocket: WebSocket):
        raise NotImplementedError

    @abstractmethod
    async def disconnect(self, user_id: int, websocket: WebSocket):
        raise NotImplementedError