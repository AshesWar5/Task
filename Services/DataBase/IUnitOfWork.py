from abc import ABC, abstractmethod

from Services.DataBase.Repositories.GoalRepository import GoalRepository
from Services.DataBase.Repositories.PointsTransactionRepository import PointsTransactionRepository
from Services.DataBase.Repositories.TaskRepository import TaskRepository
from Services.DataBase.Repositories.UserRepository import UserRepository


class IUnitOfWork(ABC):
    """One transaction. Repositories are typed attributes of the unit of work.

    async with database_factory.unit_of_work() as uow:
        ...
    Exit without an exception commits, an exception rolls everything back."""

    users: UserRepository
    points: PointsTransactionRepository
    goals: GoalRepository
    tasks: TaskRepository

    @abstractmethod
    async def __aenter__(self) -> 'IUnitOfWork':
        raise NotImplementedError

    @abstractmethod
    async def __aexit__(self, exc_type, exc_value, traceback):
        raise NotImplementedError
