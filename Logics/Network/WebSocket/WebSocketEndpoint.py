from fastapi.params import Query
from starlette.websockets import WebSocket

from Infractructure.Endpoint.EndpointServerAbstract import EndpointServerAbstract
from Logics.Network.INetworkConnection import INetworkController

class WebSocketEndpoint(EndpointServerAbstract):
    async def build(self, handler: INetworkController):
        self.handler = handler

    async def initialize(self):
        self.router.add_api_websocket_route('/ws/', self.websocket_endpoint)

    async def websocket_endpoint(self, websocket: WebSocket, token: str = Query(None),
                                 user_id: int = Query(None)):
        await self.handler.accept(user_id, websocket)