from enum import Enum


class NetworkStatusType(int, Enum):
    Ok = 200,
    NotExist = 404,
    Error = 500