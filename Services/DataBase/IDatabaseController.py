from abc import abstractmethod

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker


class IDatabaseController:
    @property
    @abstractmethod
    def session_factory(self) -> async_sessionmaker[AsyncSession]:
        raise NotImplementedError
