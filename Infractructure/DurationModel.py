from datetime import timedelta

from pydantic import BaseModel


class DurationModel(BaseModel):
    duration: timedelta = None
    duration_str: str = None
    hour: int = 0
    minute: int = 0
    second: int = 0

    def __init__(self, **data):
        super().__init__(**data)
        days, seconds = self.duration.days, self.duration.seconds
        self.hour = days * 24 + seconds // 3600
        self.minute = (seconds % 3600) // 60
        self.second = seconds % 60
        self.duration_str = f"{days}:{self.minute}:{self.second}"