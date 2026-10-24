from typing import Type

from Logics.Keyboard.KeyboardModels import KeyboardMarkupCommandType, KeyboardInlineCommandType


class KeyboardAbstract:
    def __init__(self):
        self.initialize()

    def initialize(self):
        pass


class KeyboardMarkup(KeyboardAbstract):
    def __init__(self, commands: Type[KeyboardMarkupCommandType]):
        self.commands = commands
        super().__init__()


class KeyboardInline(KeyboardAbstract):
    def __init__(self, commands: Type[KeyboardInlineCommandType]):
        self.commands = commands
        super().__init__()
