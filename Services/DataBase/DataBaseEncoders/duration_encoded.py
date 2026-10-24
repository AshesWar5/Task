import json
import isodate
from datetime import timedelta

import sqlalchemy.types as types

__all__ = ["DurationEncoded"]

from pydantic import BaseModel

from Infractructure.DurationModel import DurationModel
from Infractructure.HelpMethods import received_split_text_by_symbols


class DurationEncoded(types.TypeDecorator):
    """To convert timedelta to a string and back."""
    impl = types.Text

    def __init__(self, _class: BaseModel = None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._class = _class

    def process_bind_param(self, value, dialect):
        if value is None:
            return None

        if isinstance(value, DurationModel):
            value.duration = isodate.duration_isoformat(value.duration)
            return json.dumps(value.__dict__, default=str)
        else:
            hour = 0.0
            minute = 0.0
            second = 0.0

            try:
                result = received_split_text_by_symbols(value, [':', ':', ':'])
            except:
                result = received_split_text_by_symbols(value, [':', ':', ':'])
            else:
                result = received_split_text_by_symbols(value, [':', ':'])

            for index in range(len(result)):
                if index == 0:
                    hour = float(result[index])
                elif index == 1:
                    minute = float(result[index])
                elif index == 2:
                    second = float(result[index])

            duration = DurationModel(duration=timedelta(hours=hour, minutes=minute, seconds=second),
                                     hour=hour, minute=minute, second=second)
            duration.duration = isodate.duration_isoformat(duration.duration)
            return json.dumps(duration.__dict__, default=str)

    def process_result_value(self, value, dialect):
        if value is None:
            return {}
        else:
            return self._class.parse_raw(value)
