from alembic import command
from alembic.config import Config as AlembicConfig
from sqlalchemy import Connection, event
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine

from Infractructure.IDisposable import IDisposable
from Infractructure.IInitialize import IInitialize
from Services.DataBase.DatabaseConfig import DatabaseConfig, PROJECT_ROOT
from Services.DataBase.IDatabaseController import IDatabaseController

ALEMBIC_INI_PATH = PROJECT_ROOT / 'alembic.ini'


class DatabaseController(IDatabaseController, IInitialize, IDisposable):
    def __init__(self, config: DatabaseConfig):
        self.config = config
        self.__engine: AsyncEngine | None = None
        self.__session_factory: async_sessionmaker[AsyncSession] | None = None

    @property
    def session_factory(self) -> async_sessionmaker[AsyncSession]:
        if self.__session_factory is None:
            raise RuntimeError('DatabaseController is not initialized.')

        return self.__session_factory

    async def initialize(self):
        self.__engine = create_async_engine(self.config.url)
        if self.config.use_sqlite is True:
            event.listen(self.__engine.sync_engine, 'connect', self.__enable_sqlite_foreign_keys)

        # expire_on_commit=False: loaded objects stay readable after the unit of work is closed.
        self.__session_factory = async_sessionmaker(self.__engine, expire_on_commit=False)

        await self.__upgrade_schema()

    async def disposable(self):
        if self.__engine is not None:
            await self.__engine.dispose()
            self.__engine = None
            self.__session_factory = None

    async def __upgrade_schema(self):
        """Applies all Alembic migrations that the database does not have yet."""
        async with self.__engine.begin() as connection:
            await connection.run_sync(self.__run_alembic_upgrade)

    def __run_alembic_upgrade(self, connection: Connection):
        alembic_config = AlembicConfig(str(ALEMBIC_INI_PATH))
        # alembic/env.py uses this connection instead of creating its own engine.
        alembic_config.attributes['connection'] = connection
        command.upgrade(alembic_config, 'head')

    @staticmethod
    def __enable_sqlite_foreign_keys(dbapi_connection, connection_record):
        # SQLite ignores foreign keys unless they are enabled for every connection.
        cursor = dbapi_connection.cursor()
        cursor.execute('PRAGMA foreign_keys=ON')
        cursor.close()
