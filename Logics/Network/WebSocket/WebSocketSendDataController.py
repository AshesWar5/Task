from Logics.Network.IResponseNetwork import IResponseNetwork
from Logics.Network.WebSocket.IWebSocketSendDataController import IWebSocketSendDataController
from Logics.Network.WebSocket.IWebSocketSendDataHandler import IWebSocketSendDataHandler
from Logics.Network.WebSocket.WebSocketChannelEventBusType import WebSocketChannelEventBusType
from Logics.Network.WebSocket.WebSocketSendDataUserType import WebSocketSendDataUserType
from Services.DataBase.IDatabaseLocalService import IDatabaseLocalService
from Services.Json.IJsonService import IJsonService


class WebSocketSendDataController(IWebSocketSendDataController):
    def __init__(self, jsonService: IJsonService, websocket: IWebSocketSendDataHandler,
                 db_local: IDatabaseLocalService):
        self.jsonService = jsonService
        self.websocket = websocket
        self.db_local = db_local

    async def send_data_user(self, user_id: int, data: IResponseNetwork) -> bool:
        json = self.__get_json([user_id], data)
        if json is not None:
            await self.db_local.publish(WebSocketChannelEventBusType.SEND_MESSAGE.value, json)
            return True

        return False

    async def send_data_all_user(self, data: IResponseNetwork) -> bool:
        json = self.__get_json([-1], data, WebSocketSendDataUserType.ALL_USERS)
        if json is not None:
            await self.db_local.publish(WebSocketChannelEventBusType.SEND_MESSAGE, json)
            return True

        return False

    async def send_data_defined_users(self, data: IResponseNetwork,
                                      id_users: list[int]) -> bool:
        json = self.__get_json(id_users, data, WebSocketSendDataUserType.ALL_USERS_DEFINED)
        if json is not None:
            await self.db_local.publish(WebSocketChannelEventBusType.SEND_MESSAGE, json)
            return True

        return False

    async def send_data_all_users_except(self, data: IResponseNetwork,
                                         id_users: list[int]) -> bool:
        json = self.__get_json(id_users, data, WebSocketSendDataUserType.ALL_USERS_EXCEPT)
        if json is not None:
            await self.db_local.publish(WebSocketChannelEventBusType.SEND_MESSAGE, json)
            return True

        return False

    def __get_json(self, users_ids: list[int], data: IResponseNetwork,
                   send_data_user_type=WebSocketSendDataUserType.CONCRETE_USER) -> str | None:
        if data is not None:
            json = self.jsonService.convert_to_json(data)
            if json is not None or json != "":
                return str({
                    'users_ids': users_ids,
                    'send_data_user_type' : send_data_user_type.name,
                    'data': json,
                })

        return None