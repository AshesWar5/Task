from abc import abstractmethod
from typing import TypeVar

from Logics.Goal.GoalKeyboard import GoalKeyboard
from Logics.Keyboard.Keyboard import KeyboardAbstract
from Logics.Keyboard.KeyboardCommon.OtherKeyboard import OtherKeyboard
from Logics.Keyboard.KeyboardModels import KeyboardVariantType, KeyboardMarkupCommandType, KeyboardInlineCommandType
from Logics.MenuMain.MenuMainKeyboard import MenuMainKeyboard
from Logics.Task.TaskKeyboard import TaskKeyboard
from Logics.Welcome.WelcomeKeyboard import WelcomeKeyboard


class IKeyboardFactory:
    TKeyboard = TypeVar("TKeyboard", bound=KeyboardAbstract)

    @abstractmethod
    async def get(self, type: KeyboardVariantType) -> TKeyboard | None:
        raise NotImplementedError()

class KeyboardFactory(IKeyboardFactory):
    def __init__(self):
        self.data: dict[KeyboardVariantType, KeyboardAbstract] = {}

    async def get(self, type: KeyboardVariantType):
        keyboard: KeyboardAbstract | None = None

        if type in self.data:
            return self.data[type]

        if type == KeyboardVariantType.OTHER:
            keyboard = OtherKeyboard(KeyboardMarkupCommandType)

        if type == KeyboardVariantType.MENU_MAIN:
            keyboard = MenuMainKeyboard(KeyboardMarkupCommandType)

        if type == KeyboardVariantType.WELCOME:
            keyboard = WelcomeKeyboard(KeyboardInlineCommandType)

        if type == KeyboardVariantType.GOAL:
            keyboard = GoalKeyboard(KeyboardInlineCommandType)

        if type == KeyboardVariantType.TASK:
            keyboard = TaskKeyboard(KeyboardInlineCommandType)

        if keyboard is not None:
            self.data[type] = keyboard

        return keyboard
