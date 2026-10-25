import re
from enum import Enum

from aiogram.filters.callback_data import CallbackData
from aiogram.fsm.state import StatesGroup, State


class TaskStates(StatesGroup):
    name = State()
    start = State()
    start_custom = State()
    duration = State()
    duration_custom = State()
    overlap = State()
    goal = State()
    points = State()
    points_custom = State()


class TaskAction(str, Enum):
    PLAN = 'plan'
    NEW = 'new'
    START = 'start'
    START_CUSTOM = 'start_custom'
    DURATION = 'dur'
    DURATION_CUSTOM = 'dur_custom'
    OVERLAP_ADD = 'overlap_add'
    OVERLAP_CHANGE_TIME = 'overlap_time'
    GOAL = 'goal'
    POINTS = 'points'
    POINTS_CUSTOM = 'points_custom'
    BACK = 'back'
    CANCEL = 'cancel'


class TaskCallback(CallbackData, prefix='task'):
    action: TaskAction
    # None, not '': aiogram unpacks an empty value as None.
    value: str | None = None


# Minutes from now.
START_OPTIONS = (0, 30, 60)
DURATION_OPTIONS = (15, 30, 45, 60, 90, 120)
DURATION_MIN = 5
DURATION_MAX = 12 * 60
POINTS_OPTIONS = (10, 20, 30)
POINTS_MIN = 1
POINTS_MAX = 1000

_hours_units = r'(?:ч|час|часа|часов|h)'
_minutes_units = r'(?:м|мин|минут|минута|минуты|m)'
_duration_pattern = re.compile(rf'^(\d+(?:[.,]\d+)?)\s*({_hours_units}|{_minutes_units})?\.?$')
_hours_minutes_pattern = re.compile(rf'^(\d+)\s*{_hours_units}\.?\s*(\d+)\s*{_minutes_units}?\.?$')


def parse_duration(text: str) -> int | None:
    """Minutes from a typed duration: 90, 90 мин, 1,5 ч, 2ч, 1 ч 30 мин. A number without a unit is minutes."""
    text = text.strip().lower()

    match = _hours_minutes_pattern.match(text)
    if match is not None:
        return int(match.group(1)) * 60 + int(match.group(2))

    match = _duration_pattern.match(text)
    if match is None:
        return None

    value = float(match.group(1).replace(',', '.'))
    unit = match.group(2)
    if unit is not None and re.fullmatch(_hours_units, unit):
        value *= 60

    return round(value)


def format_duration(minutes: int) -> str:
    """15 мин, 1 ч, 1,5 ч, 1 ч 40 мин."""
    hours, rest = divmod(minutes, 60)
    if hours == 0:
        return f'{rest} мин'
    if rest == 0:
        return f'{hours} ч'
    if rest == 30:
        return f'{hours},5 ч'
    return f'{hours} ч {rest} мин'
