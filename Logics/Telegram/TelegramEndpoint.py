import asyncio

from aiogram import types, Dispatcher, Bot
from fastapi import HTTPException
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.status import HTTP_200_OK

from Infractructure.Config import ServerConfig
from Infractructure.Endpoint.EndpointServerAbstract import EndpointServerAbstract
from Logics.Telegram.TelegramHander import TelegramHandler


class TelegramEndpoint(EndpointServerAbstract):
    async def build(self, handler: TelegramHandler, server_config: ServerConfig,
                    bot: Bot, dp: Dispatcher):
        self.handler = handler
        self.server_config = server_config
        self.bot = bot
        self.dp = dp
        self.use_webhook = handler.telegram_config.use_webhook
        self.__polling_task: asyncio.Task | None = None

    async def initialize(self):
        if self.use_webhook is True:
            await self.bot.set_webhook(f'{self.server_config.url_server}/telegram/webhook/')
            self.router.add_api_route('/telegram/webhook/', self.process_webhook,
                                      methods=['POST'])
        else:
            # Polling does not work while a webhook is set.
            await self.bot.delete_webhook()
            # The bot session is closed by TelegramHandler, signals are handled by uvicorn.
            self.__polling_task = asyncio.create_task(
                self.dp.start_polling(self.bot, handle_signals=False, close_bot_session=False))

    async def disposable(self):
        if self.use_webhook is True:
            await self.bot.delete_webhook(drop_pending_updates=True)
        elif self.__polling_task is not None:
            try:
                await self.dp.stop_polling()
            except RuntimeError:
                # Polling has already stopped.
                pass
            await self.__polling_task
            self.__polling_task = None

    async def process_webhook(self, request: Request) -> JSONResponse:
        try:
            update = await request.json()
            update_obj = types.Update(**update)
            await self.dp._process_update(self.bot, update_obj)
            return JSONResponse(content='', status_code=HTTP_200_OK)
        except Exception as e:
            self.logger.error(f"Ошибка при обработке webhook: {e}")
            raise HTTPException(status_code=400, detail="Invalid request")