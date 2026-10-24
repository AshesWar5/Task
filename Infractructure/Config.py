from dataclasses import dataclass

from environs import Env

from Infractructure.ConfigAbstract import ConfigAbstract
from Infractructure.ServerServiceModeType import ServerServiceModeType
from Logics.Network.Http.ApiConfig import ApiConfig
from Logics.Telegram.TelegramConfig import TelegramConfig
from Logics.Telegram.TelegramModels import TelegramMessageConfig
from Services.DataBase.DatabaseConfig import DatabaseConfig, PROJECT_ROOT

ENV_PATH = PROJECT_ROOT / '.env'

class ServerConfig(ConfigAbstract):
    def initialize(self):
        self.url_server = ''
        self.name_project = ''

    def detect_data(self, server_service_mode: ServerServiceModeType, env: Env, **kwargs):
        # Public HTTPS address of this server, needed only in webhook mode.
        self.url_server = env.str('WEBHOOK_URL', '')
        self.name_project = '<b>Tempo</b>'

@dataclass
class Config:
    db: DatabaseConfig
    server: ServerConfig
    telegram_message: TelegramMessageConfig
    telegram: TelegramConfig
    api_config: ApiConfig

def get_env(path: str = str(ENV_PATH)) -> Env:
    """Secrets and machine-specific values: the .env file plus the process environment."""
    env = Env()
    env.read_env(path)
    return env

def load_config(server_service_mode: ServerServiceModeType) -> Config:
    env = get_env()

    return Config(
        db=DatabaseConfig(server_service_mode, env=env),
        telegram_message=TelegramMessageConfig(server_service_mode),
        telegram=TelegramConfig(server_service_mode, env=env),
        api_config=ApiConfig(server_service_mode),
        server=ServerConfig(server_service_mode, env=env),
    )
