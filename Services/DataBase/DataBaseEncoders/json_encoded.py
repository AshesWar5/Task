import sqlalchemy.types as types
from pydantic import BaseModel

__all__ = ["JsonEncoded"]

class JsonEncoded(types.TypeDecorator):
    """Convert a class to JSON format and to a rotation."""
    impl = types.Text

    def __init__(self, _class: BaseModel = None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._class = _class

    def process_bind_param(self, value, dialect):
        if value is None:
            return {}
        else:
            try:
                return value.model_dump_json()
            except:
                return {}

    def process_result_value(self, value, dialect):
        if value is None:
            return {}
        else:
            try:
                return self._class.parse_raw(value)
            except:
                return {}
