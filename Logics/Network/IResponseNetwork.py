from pydantic import BaseModel

from Logics.Network.NetworkStatusType import NetworkStatusType


class IResponseNetwork(BaseModel):
    status: int = NetworkStatusType.Ok
    error: str = ''
    event_name: str = ''

    is_success: bool = status == NetworkStatusType.Ok