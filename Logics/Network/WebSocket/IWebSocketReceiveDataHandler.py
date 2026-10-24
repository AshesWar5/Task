from Logics.FireEvent.FireEvent import FireEvent
from Infractructure.IBuildClass import IBuildClass


class IWebSocketReceiveDataHandler(IBuildClass):
    async def build(self, **kwargs):
        self.event_last_received_data = FireEvent()