from enum import Enum


class UserRoleType(int, Enum):
    VISITOR = 1,
    USER = 2,
    ADMIN = 4,
    SUPER_ADMIN = 5
