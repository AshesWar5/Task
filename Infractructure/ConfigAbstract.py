from abc import abstractmethod

from Infractructure.IInitialize import IInitialize
from Infractructure.ServerServiceModeType import ServerServiceModeType


class ConfigAbstract(IInitialize):
    def __init__(self, server_service_mode: ServerServiceModeType,
                 **kwargs):
        self.initialize()
        self.detect_data(server_service_mode, **kwargs)

    @abstractmethod
    def detect_data(self, server_service_mode: ServerServiceModeType,
                    **kwargs):
        raise NotImplementedError
