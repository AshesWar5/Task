import sqlalchemy.types as types

__all__ = ["DictEncoded"]

from Infractructure.HelpMethods import convert_text_to_dict

class DictEncoded(types.TypeDecorator):
    """Converting a dictionary to a string and back."""
    impl = types.Text
        
    def process_bind_param(self, value, dialect):
        if value is None:
            return ''
        else:
            return str(value).replace(':', '/')

    def process_result_value(self, value, dialect):
        if value is '' or value is None:
            return dict
        else:
            return convert_text_to_dict(value)