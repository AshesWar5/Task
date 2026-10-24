from Infractructure.ConfigAbstract import ConfigAbstract
from Infractructure.ServerServiceModeType import ServerServiceModeType

class ApiConfig(ConfigAbstract):
    """URLs of external HTTP APIs used through INetworkController."""

    def initialize(self):
        pass

    def detect_data(self, server_service_mode: ServerServiceModeType,
                    **kwargs):
        pass
