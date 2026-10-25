from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from Services.DataBase.IUnitOfWork import IUnitOfWork
from Services.DataBase.Repositories.GoalRepository import GoalRepository
from Services.DataBase.Repositories.PointsTransactionRepository import PointsTransactionRepository
from Services.DataBase.Repositories.TaskRepository import TaskRepository
from Services.DataBase.Repositories.UserRepository import UserRepository


class UnitOfWork(IUnitOfWork):
    def __init__(self, session_factory: async_sessionmaker[AsyncSession]):
        self.__session_factory = session_factory
        self.__session: AsyncSession | None = None

    async def __aenter__(self) -> 'UnitOfWork':
        if self.__session is not None:
            raise RuntimeError('UnitOfWork is already started, create a new one.')

        self.__session = self.__session_factory()
        # Repositories are created here with the shared session.
        self.users = UserRepository(self.__session)
        self.points = PointsTransactionRepository(self.__session)
        self.goals = GoalRepository(self.__session)
        self.tasks = TaskRepository(self.__session)
        return self

    async def __aexit__(self, exc_type, exc_value, traceback):
        try:
            if exc_type is None:
                await self.__session.commit()
            else:
                await self.__session.rollback()
        finally:
            await self.__session.close()
