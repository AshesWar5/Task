from abc import ABC, abstractmethod


class IBuildClass(ABC):
    @abstractmethod
    async def build(self, **kwargs):
        raise NotImplementedError