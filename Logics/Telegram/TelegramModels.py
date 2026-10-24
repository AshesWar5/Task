from enum import Enum

from Infractructure.ConfigAbstract import ConfigAbstract
from Infractructure.ServerServiceModeType import ServerServiceModeType


class TelegramMessageConfig(ConfigAbstract):
    def initialize(self):
        pass

    def detect_data(self, server_service_mode: ServerServiceModeType,
                    **kwargs):
        pass

class TelegramMessageEffectType(str, Enum):
    CONFETTI = '5046509860389126442'
    HEART = '5159385139981059251'
    LIKE = '5107584321108051014'
    DISLIKE = '5104858069142078462'
    FIRE = '5104841245755180586'
    POOP = '5046589136895476101'