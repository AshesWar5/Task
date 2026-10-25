from enum import Enum

from aiogram.filters.callback_data import CallbackData
from aiogram.fsm.state import StatesGroup, State


class GoalStates(StatesGroup):
    name = State()


class GoalAction(str, Enum):
    LIST = 'list'
    ARCHIVE_LIST = 'archive_list'
    CARD = 'card'
    STATISTICS = 'stats'
    NEW = 'new'
    RENAME = 'rename'
    ARCHIVE = 'archive'
    RESTORE = 'restore'
    CANCEL = 'cancel'


class GoalCallback(CallbackData, prefix='goal'):
    action: GoalAction
    id_goal: int | None = None


class GoalOperationResult(str, Enum):
    SUCCESS = 'success'
    NOT_FOUND = 'not_found'
    DUPLICATE_NAME = 'duplicate_name'
