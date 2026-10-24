from dataclasses import dataclass

from environs import Env

from Infractructure.ConfigAbstract import ConfigAbstract
from Infractructure.ServerServiceModeType import ServerServiceModeType

class TelegramConfig(ConfigAbstract):
    def initialize(self):
        self.token = ''
        # False: updates are received by long polling (no public HTTPS address needed).
        self.use_webhook = False

    def detect_data(self, server_service_mode: ServerServiceModeType, env: Env, **kwargs):
        self.token = env.str('BOT_TOKEN')

@dataclass
class TelegramCommandConfig:
    start = 'start'
    help = 'help'
    menu_main = 'menu'
