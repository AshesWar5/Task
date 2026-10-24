import sqlalchemy.types as types

__all__ = ["BooleanEncoded"]

class BooleanEncoded(types.TypeDecorator):
    """Converts 'True'/'False' strings and booleans to a boolean column."""
    impl = types.Boolean
        
    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        else:
            result = False
            value = str(value)
            if isinstance(value, str):
                if value == 'True':
                    result = True
            elif isinstance(value, bool):
                result = value

            return result

    def process_result_value(self, value, dialect):
        if value is None:
            return None
        else:
            return value