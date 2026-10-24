from abc import abstractmethod


class IInitialize:
    @abstractmethod
    async def initialize(self):
        raise NotImplementedError