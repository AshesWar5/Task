from Infractructure.Bind import Bind
from Logics.Network.Http.HttpController import HttpController
from Logics.Network.Http.IHttpController import IHttpController
from Services.DataBase.IDatabaseFactory import IDatabaseFactory
from Services.Logger.ILoggerService import ILoggerService
from Logics.Network.INetworkConnection import INetworkController
from Logics.Network.NetworkController import NetworkController
from Logics.Network.WebSocket.IWebSocketConnectionHandler import IWebSocketConnectionHandler
from Logics.Network.WebSocket.IWebSocketSendDataController import IWebSocketSendDataController


class NetworkBind(Bind):
    def __init__(self, logger: ILoggerService,
                 webSocketConnection: IWebSocketConnectionHandler,
                 webSocketSendData: IWebSocketSendDataController,
                 databaseFactory: IDatabaseFactory):
        Bind.__init__(self)
        self.http: IHttpController = HttpController(logger, None, databaseFactory, None)
        self.network: INetworkController = NetworkController()

        self.add(self.http)
        self.add(self.network, websocketConnection=webSocketConnection,
                 webSocketSendData=webSocketSendData, http=self.http)