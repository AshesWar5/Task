from abc import ABC, abstractmethod

from Logics.Network.IResponseNetwork import IResponseNetwork


class IWebSocketSendDataController(ABC):
    @abstractmethod
    async def send_data_user(self, user_id: int, data: IResponseNetwork) -> bool:
        raise NotImplementedError

    @abstractmethod
    async def send_data_all_user(self, data: IResponseNetwork) -> bool:
        raise NotImplementedError

    @abstractmethod
    async def send_data_defined_users(self, data: IResponseNetwork,
                                      id_users: list[int]) -> bool:
        raise NotImplementedError

    @abstractmethod
    async def send_data_all_users_except(self, data: IResponseNetwork,
                                         id_users: list[int]) -> bool:
        raise NotImplementedError