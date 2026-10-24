from starlette.websockets import WebSocket, WebSocketDisconnect

from Infractructure.Handler.HandlerServerAbstract import HandlerServerAbstract
from Infractructure.HelpMethods import convert_text_to_dict, convert_text_to_enum
from Logics.Network.WebSocket.IWebSocketConnectionHandler import IWebSocketConnectionHandler
from Logics.Network.WebSocket.IWebSocketReceiveDataHandler import IWebSocketReceiveDataHandler
from Logics.Network.WebSocket.IWebSocketSendDataHandler import IWebSocketSendDataHandler
from Logics.Network.WebSocket.WebSocketChannelEventBusType import WebSocketChannelEventBusType
from Logics.Network.WebSocket.WebSocketSendDataUserType import WebSocketSendDataUserType
from Services.DataBase.IDatabaseLocalService import IDatabaseLocalService


class WebSocketHandler(HandlerServerAbstract, IWebSocketConnectionHandler,
                       IWebSocketSendDataHandler, IWebSocketReceiveDataHandler):
    async def build(self, db_local: IDatabaseLocalService, **kwargs):
        await IWebSocketConnectionHandler.build(self, **kwargs)
        await IWebSocketReceiveDataHandler.build(self, **kwargs)

        self.db_local = db_local

    async def initialize(self):
        await self.__create_subscribe_channel_event_bus()


    async def disposable(self):
        self.db_local.unsubscribe_channel(WebSocketChannelEventBusType.SEND_MESSAGE,
                                          self.__on_received_message_event_bus__)

    async def accept(self, user_id: int, websocket: WebSocket):
        await websocket.accept()
        if user_id not in self.connections:
            self.connections[user_id] = websocket
            await self.event_change_status_connection_user.send(id_user=user_id, status=True)

        await self.__receive_data(user_id, websocket)

    async def disconnect(self, user_id: int, websocket: WebSocket):
        if user_id in self.connections:
            await self.event_change_status_connection_user.send(id_user=user_id, status=False)
            try:
                self.connections.pop(user_id)
                print(f"Disconnect: {user_id}")
                await websocket.close()
            except:
                pass

    async def send_data_user(self, user_id: int, data: str) -> bool:
        if user_id in self.connections:
            await self.connections[user_id].send_text(data)
            self.logger.debug(f"Sent data to user: {user_id}.")
            return True
        else:
            pass
            # self.logger.warning(f"It was not possible to send a message to user {user_id} "
            #                     "because he is not in the list of connections!")

        return False

    async def send_data_all_users(self, data: str) -> bool:
        for connection in self.connections.values():
            await connection.send_text(data)

        self.logger.debug("Sent data to all users.")
        return True

    async def __receive_data(self, user_id: int, websocket: WebSocket):
        try:
            while True:
                data = await websocket.receive_text()
                await self.event_last_received_data.send(data=data)
        except WebSocketDisconnect:
            await self.disconnect(user_id, websocket)

    async def __create_subscribe_channel_event_bus(self):
        await self.db_local.create_channel(WebSocketChannelEventBusType.SEND_MESSAGE.value)
        self.db_local.subscribe_channel(WebSocketChannelEventBusType.SEND_MESSAGE.value,
                                        self.__on_received_message_event_bus__)

    async def __on_received_message_event_bus__(self, data: str) -> None:
        data_decoded = convert_text_to_dict(data)
        json: str = data_decoded['data']
        users_ids: list[int] = data_decoded['users_ids']
        send_data_user_type: WebSocketSendDataUserType =\
            convert_text_to_enum(WebSocketSendDataUserType, data_decoded['send_data_user_type'])
        if send_data_user_type == WebSocketSendDataUserType.ALL_USERS:
            await self.send_data_all_users(json)
        elif send_data_user_type == WebSocketSendDataUserType.CONCRETE_USER:
            await self.send_data_user(users_ids[0], json)
        elif send_data_user_type == WebSocketSendDataUserType.ALL_USERS_DEFINED:
            for user in users_ids:
                if user in self.connections:
                    await self.send_data_user(user, json)
        elif send_data_user_type == WebSocketSendDataUserType.ALL_USERS_EXCEPT:
            for user in self.connections.keys():
                if user not in users_ids:
                    await self.send_data_user(user, json)