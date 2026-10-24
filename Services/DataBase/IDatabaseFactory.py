from abc import ABC, abstractmethod

from Services.DataBase.IUnitOfWork import IUnitOfWork


class IDatabaseFactory(ABC):
    @abstractmethod
    def unit_of_work(self) -> IUnitOfWork:
        raise NotImplementedError
