from typing import Optional

from Logics.Network.EvenrtBaseNetwork import EventBaseNetwork

class TelegramNotificationSendEvent(EventBaseNetwork):
    id_user: int
    header: str
    description: str
    message_effect_id: Optional[str] = None
