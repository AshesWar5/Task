from abc import abstractmethod


class IWebSocketSendDataHandler:
    @abstractmethod
    async def send_data_user(self, user_id: int, data: str) -> bool:
        raise NotImplementedError

    @abstractmethod
    async def send_data_all_users(self, data: str) -> bool:
        raise NotImplementedError