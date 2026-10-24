class EnumValue:
    def __init__(self, key, value):
        self.key = key
        self.value = value

    def __repr__(self):
        return self.key

    def __str__(self):
        return self.value


class CustomEnumMeta(type):
    def __new__(mcs, name, bases, dct):
        cls = super().__new__(mcs, name, bases, dct)
        cls._members = {}
        for key, value in dct.items():
            if not key.startswith("_"):
                enum_value = EnumValue(key, value)
                setattr(cls, key, enum_value)
                cls._members[key] = enum_value
        return cls

    def __iter__(cls):
        return iter(cls._members.values())

    def keys(cls):
        return cls._members.keys()

    def values(cls):
        return [member.value for member in cls._members.values()]

    def items(cls):
        return [(key, member.value) for key, member in cls._members.items()]


class CustomEnum(metaclass=CustomEnumMeta):
    pass