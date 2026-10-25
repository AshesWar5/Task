from datetime import time
from enum import Enum

from aiogram.filters.callback_data import CallbackData
from aiogram.fsm.state import StatesGroup, State


class OnboardingStates(StatesGroup):
    timezone = State()
    wake_up_time = State()
    wake_up_time_custom = State()
    reminder_steps = State()


class OnboardingAction(str, Enum):
    TIMEZONE = 'tz'
    TIMEZONE_OTHER = 'tz_other'
    TIMEZONE_PRESETS = 'tz_presets'
    WAKE_UP_TIME = 'wake'
    WAKE_UP_TIME_OTHER = 'wake_other'
    STEPS_ACCEPT = 'steps_ok'
    STEPS_EDIT = 'steps_edit'
    STEP_TOGGLE = 'step'
    STEPS_DONE = 'steps_done'


class OnboardingCallback(CallbackData, prefix='onboarding'):
    action: OnboardingAction
    # ':' is the separator of callback data, so time is passed as minutes since midnight.
    # None, not '': aiogram unpacks an empty value as None.
    value: str | None = None


def format_utc_offset(hours: int) -> str:
    sign = '+' if hours >= 0 else '−'
    return f'UTC{sign}{abs(hours)}'


def offset_to_timezone(hours: int) -> str:
    # The sign of Etc/GMT zones is inverted: Etc/GMT-5 is UTC+5.
    if hours == 0:
        return 'Etc/GMT'
    return f'Etc/GMT{-hours:+d}'


def format_reminder_step_short(step: int) -> str:
    if step == 0:
        return 'В начале'
    sign = '+' if step > 0 else '−'
    return f'{sign}{abs(step)} мин'


TIMEZONE_PRESETS: dict[str, str] = {
    'Europe/Moscow': 'Москва UTC+3',
    'Asia/Yekaterinburg': 'Екатеринбург UTC+5',
}
TIMEZONE_OFFSETS: dict[str, str] = {offset_to_timezone(hours): format_utc_offset(hours) for hours in range(-12, 15)}
WAKE_UP_TIME_OPTIONS = (time(6, 0), time(6, 30), time(7, 0), time(7, 30), time(8, 0))
# Minutes relative to the start of a task.
REMINDER_STEP_OPTIONS = (-15, -10, -5, 0, 5, 10, 15, 30)
