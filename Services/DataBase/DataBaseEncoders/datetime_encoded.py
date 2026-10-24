from datetime import time, datetime
from typing import Union

import sqlalchemy.types as types

__all__ = ["DatetimeEncoded"]

from Infractructure.HelpMethods import convert_datetime
from Infractructure.TimeType import TimeType


class DatetimeEncoded(types.TypeDecorator):
    """To convert datetime or time to string and vice versa."""
    impl = types.String

    def __init__(self, type_data: Union[time, datetime], *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.type_data = type_data

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        else:
            return str(value)

    def process_result_value(self, value, dialect):
        if value is None:
            return None
        else:
            if self.type_data is datetime:
                return convert_datetime(value, TimeType.DATETIME)
            else:
                return datetime.strptime(value, "%H:%M:%S").time()
