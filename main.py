import logging
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI
from fastapi.routing import APIRouter
from starlette.middleware.cors import CORSMiddleware

from Infractructure.Config import load_config
from Infractructure.Endpoint.EndpointBind import EndpointBind
from Infractructure.Handler.HandlerBind import HandlerBind
from Infractructure.ServerServiceModeType import ServerServiceModeType
from Logics.Keyboard.KeyboardFactory import KeyboardFactory
from Logics.Network.NetworkBind import NetworkBind
from Logics.Network.WebSocket.WebSocketBind import WebSocketBind
from Services.DataBase.DataBaseBind import DataBaseBind
from Services.ServiceBind import ServiceBind


@asynccontextmanager
async def lifespan(app: FastAPI):
    logging.basicConfig(
        level=logging.INFO,
        format=u'%(filename)s:%(lineno)d #%(levelname)-8s [%(asctime)s] - %(name)s - %(message)s',
    )

    await database.initialize()
    await build()
    await initialize()
    app.include_router(router)

    yield

    await disposable()
    await database.database_local.disposable()

# def swagger_monkey_patch(*args, **kwargs):
#     return get_swagger_ui_html(
#         *args, **kwargs,
#         swagger_js_url="https://cdn.staticfile.net/swagger-ui/5.2.0/swagger-ui-bundle.min.js",
#         swagger_css_url="https://cdn.staticfile.net/swagger-ui/5.2.0/swagger-ui.min.css")
#
# applications.get_swagger_ui_html = swagger_monkey_patch

server_service_mode = ServerServiceModeType.TEST_LOCAL
router_prefix = ''
port = 0
count_workers = 1

if server_service_mode == ServerServiceModeType.TEST_LOCAL:
    router_prefix = '/test/tg'
    # Ports below 1024 need root on macOS.
    port = 8000
elif server_service_mode == ServerServiceModeType.TEST_NETWORK:
    router_prefix = '/test/tg'
    port = 9001
elif server_service_mode == ServerServiceModeType.TEST_LIVE:
    router_prefix = '/test-live/tg'
    port = 9011
elif server_service_mode == ServerServiceModeType.LIVE:
    router_prefix = '/live/tg'
    port = 8001

cors_origins = [f'http://localhost:{port}']

app = FastAPI(lifespan=lifespan)
router = APIRouter(prefix=router_prefix)
logger = logging.getLogger(__name__)

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

config = load_config(server_service_mode)

#binds
#dataBase
database = DataBaseBind(config.db)
#services
services = ServiceBind()
#webSocket
websocket = WebSocketBind(services.logger, services.json, database.factory,
                          database.database_local)
#network
network = NetworkBind(services.logger, websocket.connection, websocket.sendData,
                      database.factory)

keyboard_factory = KeyboardFactory()

#handlers
handlers = HandlerBind(services.logger, database.factory, config.server,
                       network.network, database.database_local, config.telegram_message,
                       config.telegram, keyboard_factory, config.db, config.api_config)
#endpoints
endpoints = EndpointBind(router, services.logger, config.server, network.network,
                         handlers.telegram, handlers.telegram.dp, handlers.welcome, handlers.menu_main,
                         handlers.goal, handlers.task, handlers.user)

async def build():
    await services.build()
    await database.build()
    await websocket.build()
    await network.build()
    await handlers.build()
    await endpoints.build()

async def initialize():
    await services.initialize()
    await websocket.initialize()
    await network.initialize()
    await handlers.initialize()
    await endpoints.initialize()

async def disposable():
    # Reverse order of initialize(): endpoints stop polling before handlers close the bot session.
    await endpoints.disposable()
    await handlers.disposable()
    await network.disposable()
    await websocket.disposable()
    await database.disposable()
    await services.disposable()

if __name__ == '__main__':
    uvicorn.run('main:app', host='localhost', port=port, reload=False,
                workers=count_workers)