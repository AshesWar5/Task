from enum import Enum

class WebSocketChannelEventBusType(str, Enum):
    SEND_MESSAGE = 'Send Message'