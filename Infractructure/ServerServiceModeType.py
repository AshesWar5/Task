from enum import Enum

class ServerServiceModeType(int, Enum):
    TEST_LOCAL = 0
    TEST_NETWORK = 1
    TEST_LIVE = 2
    LIVE = 3