from enum import Enum

from Infractructure.EnumCustom import CustomEnum


class KeyboardVariantType(str, Enum):
    OTHER = 0
    MENU_MAIN = 1
    WELCOME = 2


class KeyboardBaseCommandType(str, CustomEnum):
    ANSWER_YES = 'Да ✅'
    ANSWER_NO = 'Нет ❌'


class KeyboardMarkupCommandType(KeyboardBaseCommandType):
    CANCEL = 'Отмена ❌'


class KeyboardInlineCommandType(KeyboardBaseCommandType):
    BACK = 'Назад 🔙'
    TIMEZONE_OTHER = 'Другой…'
    TIME_OTHER = 'Другое…'
    ACCEPT = '✅ Подходит'
    EDIT = '✏️ Изменить'
    DONE = '✅ Готово'
