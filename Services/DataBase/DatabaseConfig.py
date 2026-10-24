from pathlib import Path

from environs import Env

from Infractructure.ConfigAbstract import ConfigAbstract
from Infractructure.ServerServiceModeType import ServerServiceModeType

PROJECT_ROOT = Path(__file__).resolve().parents[2]

class DatabaseConfig(ConfigAbstract):
    def initialize(self):
        # True: SQLite file next to the project. False: PostgreSQL with the parameters below.
        self.use_sqlite = True
        self.sqlite_path = PROJECT_ROOT / 'task.db'
        self.host = ''
        self.port = 5432
        self.password = ''
        self.user = ''
        self.database = ''
        self.host_redis = ''
        self.port_redis = 6379
        self.id_db_redis = -1
        # False: FSM, anti-flood and pub/sub are kept in process memory instead of Redis.
        self.use_redis = False

    @property
    def url(self) -> str:
        if self.use_sqlite is True:
            return f'sqlite+aiosqlite:///{self.sqlite_path}'

        return f'postgresql+asyncpg://{self.user}:{self.password}@{self.host}:{self.port}/{self.database}'

    def detect_data(self, server_service_mode: ServerServiceModeType, env: Env, **kwargs):
        # PostgreSQL and Redis are needed only when use_sqlite / use_redis are switched.
        self.host = env.str('DB_HOST', 'localhost')
        self.port = env.int('DB_PORT', 5432)
        self.user = env.str('DB_USER', '')
        self.password = env.str('DB_PASSWORD', '')
        self.database = env.str('DB_NAME', '')
        self.host_redis = env.str('REDIS_HOST', 'localhost')
        self.port_redis = env.int('REDIS_PORT', 6379)

        if server_service_mode == ServerServiceModeType.TEST_LOCAL:
            self.id_db_redis = 0
        elif server_service_mode == ServerServiceModeType.TEST_NETWORK:
            self.id_db_redis = 0
        elif server_service_mode == ServerServiceModeType.TEST_LIVE:
            self.id_db_redis = 1
        elif server_service_mode == ServerServiceModeType.LIVE:
            self.id_db_redis = 2
