from aiogram import Router
from fastapi import APIRouter

from Infractructure.IBuildClass import IBuildClass
from Infractructure.IDisposable import IDisposable
from Infractructure.IInitialize import IInitialize
from Services.Logger.ILoggerService import ILoggerService

class IEndpointAbstract(IInitialize, IDisposable, IBuildClass):
    async def build(self, **kwargs):
        pass

    async def disposable(self):
        pass

class EndpointAbstract(IEndpointAbstract):
    def __init__(self, logger: ILoggerService):
        self.logger = logger

class EndpointServerAbstract(EndpointAbstract):
    def __init__(self, router: APIRouter, logger: ILoggerService):
        super().__init__(logger)
        self.router = router

class EndpointTelegramAbstract(EndpointAbstract):
    def __init__(self, router: Router, logger: ILoggerService):
        super().__init__(logger)
        self.router = router