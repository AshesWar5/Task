from typing import Type, Callable, Coroutine

from Services.Json.IJsonService import IJsonService
from Services.Logger.ILoggerService import ILoggerService
from Logics.Network.IEventNetwork import IEventNetwork


class WebSocketEventListenerController:
    def __init__(self, type: Type[IEventNetwork], logger: ILoggerService,
                 json_service: IJsonService):
        self.type = type
        self.logger = logger
        self.json_service = json_service
        self.listeners: list[Callable[[IEventNetwork], Coroutine[IEventNetwork, ..., None]]] = []
        self.count_listeners = len(self.listeners)

    def add(self, callback: Callable[[IEventNetwork], Coroutine[IEventNetwork, ..., None]]):
        if len(self.listeners) > 0 and callback is self.listeners:
            self.logger.warning("You are trying to add the same listener method that was "
                                "previously registered.")
            return

        self.listeners.append(callback)
        self.count_listeners = len(self.listeners)
        self.logger.debug(f"Listener: {self.type.__class__.__name__} -> added.")

    def remove(self, callback: Callable[[IEventNetwork], Coroutine[IEventNetwork, ..., None]]):
        if len(self.listeners) > 0 and callback is self.listeners:
            self.listeners.remove(callback)
            self.count_listeners = len(self.listeners)
            self.logger.debug(f"Listener: {self.type.__class__.__name__} -> removed.")

    async def send_data_all_listeners(self, event_name: str, data: str):
        if event_name != self.type.__class__.__name__:
            return

        type_class = self.type
        obj: type_class = self.json_service.convert_to_object(data, type_class)
        if obj is not None:
            for listener in self.listeners:
                await listener(obj)