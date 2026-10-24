from abc import abstractmethod
from typing import Type, Callable

from Logics.Network.IEventNetwork import IEventNetwork


class IWebSocketMessageRouterController:
    @abstractmethod
    def subscribe(self, event: Type[IEventNetwork],
                  callback: Callable[[IEventNetwork], None]):
        raise NotImplementedError

    @abstractmethod
    def unsubscribe(self, event: Type[IEventNetwork],
                    callback: Callable[[IEventNetwork], None]):
        raise NotImplementedError