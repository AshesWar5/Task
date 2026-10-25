from enum import Enum

from Infractructure.EnumCustom import CustomEnum


class KeyboardVariantType(str, Enum):
    OTHER = 0
    MENU_MAIN = 1
    WELCOME = 2
    GOAL = 3
    TASK = 4


class KeyboardBaseCommandType(str, CustomEnum):
    ANSWER_YES = 'Да ✅'
    ANSWER_NO = 'Нет ❌'


class KeyboardMarkupCommandType(KeyboardBaseCommandType):
    CANCEL = 'Отмена ❌'
    GOALS = '🎯 Цели'
    PLAN = '📋 План'


class KeyboardInlineCommandType(KeyboardBaseCommandType):
    BACK = 'Назад 🔙'
    TIMEZONE_OTHER = 'Другой…'
    TIME_OTHER = 'Другое…'
    ACCEPT = '✅ Подходит'
    EDIT = '✏️ Изменить'
    DONE = '✅ Готово'
    CANCEL = '✖️ Отмена'
    GOAL_NEW = '➕ Новая цель'
    GOAL_ARCHIVE_LIST = '📦 Архив'
    GOAL_STATISTICS = '📊 Статистика'
    GOAL_RENAME = '✏️ Переименовать'
    GOAL_ARCHIVE = '📦 В архив'
    GOAL_RESTORE = '♻️ Вернуть'
    STEP_BACK = '⬅️ Назад'
    TASK_NEW = '➕ Задача'
    TASK_MORE = '➕ Ещё задача'
    TO_PLAN = '📋 К плану'
    START_NOW = 'Сейчас'
    TIME_INPUT = 'Ввести время…'
    CUSTOM = 'Своё…'
    NO_GOAL = 'Без цели'
    OVERLAP_ADD = 'Всё равно добавить'
    OVERLAP_CHANGE_TIME = 'Выбрать другое время'
