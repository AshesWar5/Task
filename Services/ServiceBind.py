from Infractructure.Bind import Bind
from Services.Json.IJsonService import IJsonService
from Services.Json.JsonService import JsonService
from Services.Logger.ILoggerService import ILoggerService
from Services.Logger.LoggerService import LoggerService


class ServiceBind(Bind):
    def __init__(self):
        Bind.__init__(self)
        self.json: IJsonService = JsonService()
        self.logger: ILoggerService = LoggerService()

        self.add(self.logger)
