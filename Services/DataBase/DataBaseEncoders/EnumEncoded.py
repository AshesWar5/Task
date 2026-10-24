

__all__ = ["EnumEncoded"]

from enum import Enum

from sqlalchemy import types


class EnumEncoded(types.TypeDecorator):
    """Convert Enum to string format and to a rotation."""
    impl = types.VARCHAR

    def __init__(self, valueEnum: Enum, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.valueEnum = valueEnum

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        else:
            return value.name

    def process_result_value(self, value, dialect):
        if value is None:
            return None
        else:
            return self.valueEnum[value]