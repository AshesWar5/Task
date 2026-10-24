import re
from typing import Any, Type, Callable, Coroutine

from Infractructure.IDisposable import IDisposable
from Infractructure.IInitialize import IInitialize
from Services.Json.IJsonService import IJsonService
from Services.Logger.ILoggerService import ILoggerService
from Logics.Network.IEventNetwork import IEventNetwork
from Logics.Network.WebSocket.IWebSocketMessageRouterController import IWebSocketMessageRouterController
from Logics.Network.WebSocket.IWebSocketReceiveDataHandler import IWebSocketReceiveDataHandler
from Logics.Network.WebSocket.WebSocketEventListenerController import WebSocketEventListenerController


class WebSocketMessageRouterController(IWebSocketMessageRouterController, IInitialize, IDisposable):
    def __init__(self, websocket: IWebSocketReceiveDataHandler,
                 logger: ILoggerService, json_service: IJsonService):
        self.websocket = websocket
        self.logger = logger
        self.json_service = json_service
        self.listeners: dict[str, WebSocketEventListenerController] = {}

    async def initialize(self):
        self.websocket.event_last_received_data.subscribe(
            self.on_message_received)

    async def disposable(self):
        self.websocket.event_last_received_data.unsubscribe(
            self.on_message_received)

    def subscribe(self, event: Type[IEventNetwork],
                  callback: Callable[[IEventNetwork], Coroutine[IEventNetwork, ..., None]]):
        name_event_class = event.__class__.__name__
        if name_event_class is not self.listeners:
            self.listeners[name_event_class] = WebSocketEventListenerController(event, self.logger,
                                                                                self.json_service)

        self.listeners[name_event_class].add(callback)

    def unsubscribe(self, event: Type[IEventNetwork],
                    callback: Callable[[IEventNetwork], Coroutine[IEventNetwork, ..., None]]):
        name_event_class = event.__class__.__name__
        if name_event_class is self.listeners:
            self.listeners[name_event_class].remove(callback)
            if self.listeners[name_event_class].count_listeners <= 0:
                    self.listeners.pop(name_event_class)

    async def on_message_received(self, data: str):
        self.logger.debug("Received data from client for routering.")
        value: str = self.extract_value_from_json(data, 'event_name')
        if value is not None and value != "":
            if value is self.listeners:
                await self.listeners[value].send_data_all_listeners(value, data)

    def extract_value_from_json(self, json: str, key: str) -> Any | None:
        # Формируем регулярное выражение для поиска ключа и его значения
        pattern = r'"' + re.escape(key) +\
                  r'"\s*:\s*(?P<value>(\".*?\"|\d+|true|false|null))'
        match = re.search(pattern, json)

        if match:
            value = match.group("value")
            # Убираем кавычки для строковых значений
            if value.startswith('"') and value.endswith('"'):
                value = value[1:-1]
            return value

        return None