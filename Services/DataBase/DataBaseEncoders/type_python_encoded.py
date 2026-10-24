import sqlalchemy.types as types

__all__ = ["PythonTypeEncoded"]

class PythonTypeEncoded(types.TypeDecorator):
    """Converts from Python type to string and vice versa."""
    impl = types.Text

    def __init__(self, type: object, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.type = type

    def process_bind_param(self, value, dialect):
        return str(value)

    def process_result_value(self, value, dialect):
        if self.type is int:
            return int(value)
        elif self.type is str:
            return value
        elif self.type is bool:
            value = value.lower()
            if value == 'true':
                value = True
            else:
                value = False
            return value
        elif self.type is float:
            return float(value)
