from Infractructure.Bind import Bind
from Logics.Network.WebSocket.IWebSocketConnectionHandler import IWebSocketConnectionHandler
from Logics.Network.WebSocket.IWebSocketMessageRouterController import IWebSocketMessageRouterController
from Logics.Network.WebSocket.IWebSocketSendDataController import IWebSocketSendDataController
from Logics.Network.WebSocket.WebSocketHandler import WebSocketHandler
from Logics.Network.WebSocket.WebSocketMessageRouterController import WebSocketMessageRouterController
from Logics.Network.WebSocket.WebSocketSendDataController import WebSocketSendDataController
from Services.DataBase.IDatabaseFactory import IDatabaseFactory
from Services.DataBase.IDatabaseLocalService import IDatabaseLocalService
from Services.Json.IJsonService import IJsonService
from Services.Logger.ILoggerService import ILoggerService


class WebSocketBind(Bind):
    def __init__(self, logger: ILoggerService, json: IJsonService,
                 databaseFactory: IDatabaseFactory, db_local: IDatabaseLocalService):
        Bind.__init__(self)
        connection = WebSocketHandler(logger, None, databaseFactory, None)
        self.connection: IWebSocketConnectionHandler = connection
        self.sendData: IWebSocketSendDataController = WebSocketSendDataController(json, connection, db_local)

        messageRouter = WebSocketMessageRouterController(connection, logger, json)
        self.messageRouter: IWebSocketMessageRouterController = messageRouter

        self.add(connection, db_local=db_local)
        self.add(messageRouter)