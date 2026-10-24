from enum import Enum


class WebSocketSendDataUserType(int, Enum):
    CONCRETE_USER = 1,
    ALL_USERS = 2,
    ALL_USERS_EXCEPT = 3,
    ALL_USERS_DEFINED = 4