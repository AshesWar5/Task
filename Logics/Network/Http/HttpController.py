from typing import Type

import httpx

from Infractructure.Handler.HandlerServerAbstract import HandlerServerAbstract
from Logics.Network.Http.IHttpController import IHttpController
from Logics.Network.IEventNetwork import IEventNetwork
from Logics.Network.IResponseNetwork import IResponseNetwork
from Logics.Network.NetworkStatusType import NetworkStatusType

headers = {"Content-Type": "application/json"}

class HttpController(IHttpController, HandlerServerAbstract):
    async def build(self, timeout: int = 15):
        self.timeout = timeout

    async def post(self, url: str, event: IEventNetwork, response: Type[IResponseNetwork]) -> IResponseNetwork:
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                r = await client.post(url, json=event.model_dump(), headers=headers)
            return response.parse_obj(r.json())
        except httpx.HTTPError as e:
            return IResponseNetwork(status=NetworkStatusType.Error, error=str(e),
                                    event_name=event.event_name)

    async def get(self, url: str, event_name: str, response: Type[IResponseNetwork]) -> IResponseNetwork:
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                r = await client.get(url)
            return response.parse_obj(r.json())
        except httpx.HTTPError as e:
            return response(status=NetworkStatusType.Error, error=str(e),
                            event_name=event_name)