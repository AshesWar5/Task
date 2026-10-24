from pydantic import BaseModel


class IEventNetwork(BaseModel):
    event_name: str = None

    def __init__(self, **data):
        super().__init__(**data)

        if self.event_name is None:
            self.event_name = self.__class__.__name__