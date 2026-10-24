from abc import ABC, abstractmethod


class IUnitOfWork(ABC):
    """One transaction. Repositories are typed attributes of the unit of work.

    async with database_factory.unit_of_work() as uow:
        ...
    Exit without an exception commits, an exception rolls everything back."""

    @abstractmethod
    async def __aenter__(self) -> 'IUnitOfWork':
        raise NotImplementedError

    @abstractmethod
    async def __aexit__(self, exc_type, exc_value, traceback):
        raise NotImplementedError
