from typing import Type, TypeVar

from starlette.websockets import WebSocket

from Logics.Network.Http.IHttpController import IHttpController
from Logics.Network.IEventNetwork import IEventNetwork
from Logics.Network.INetworkConnection import INetworkController
from Logics.Network.IResponseNetwork import IResponseNetwork
from Logics.Network.WebSocket.IWebSocketConnectionHandler import IWebSocketConnectionHandler
from Logics.Network.WebSocket.IWebSocketSendDataController import IWebSocketSendDataController


class NetworkController(INetworkController, IWebSocketSendDataController,
                        IHttpController):
    TResponse = TypeVar("TResponse", bound=IResponseNetwork)

    async def build(self, websocketConnection: IWebSocketConnectionHandler,
                    webSocketSendData: IWebSocketSendDataController,
                    http: IHttpController):
        self.websocketConnection = websocketConnection
        self.websocketSendData = webSocketSendData
        self.http = http
        self.event_change_status_connection_user = \
            self.websocketConnection.event_change_status_connection_user

    async def accept(self,user_id: int, websocket: WebSocket):
        await self.websocketConnection.accept(user_id, websocket)

    async def disconnect(self,user_id: int, websocket: WebSocket):
        await self.websocketConnection.disconnect(user_id, websocket)

    async def send_data_user(self, user_id: int, data: IResponseNetwork) -> bool:
        return await self.websocketSendData.send_data_user(user_id, data)

    async def send_data_all_user(self, data: IResponseNetwork) -> bool:
        return await self.websocketSendData.send_data_all_user(data)

    async def send_data_defined_users(self, data: IResponseNetwork,
                                      id_users: list[int]) -> bool:
        return await self.websocketSendData.send_data_defined_users(data, id_users)

    async def send_data_all_users_except(self, data: IResponseNetwork,
                                         id_users: list[int]) -> bool:
        return await self.websocketSendData.send_data_all_users_except(data, id_users)

    async def post(self, url: str, event: IEventNetwork,
                   response: Type[IResponseNetwork]) -> IResponseNetwork:
        return await self.http.post(url, event, response)

    async def get(self, url: str, event: Type[IEventNetwork],
                  response: Type[TResponse]) -> TResponse:
        return await self.http.get(url, event().event_name, response)
