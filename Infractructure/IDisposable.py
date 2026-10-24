from abc import abstractmethod

class IDisposable:
    @abstractmethod
    async def disposable(self):
        raise NotImplementedError