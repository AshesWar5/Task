from aiogram.types import ReplyKeyboardMarkup, ReplyKeyboardRemove
from aiogram.utils.keyboard import ReplyKeyboardBuilder

from Logics.Keyboard.Keyboard import KeyboardMarkup


class MenuMainKeyboard(KeyboardMarkup):
    def get_menu(self, is_admin: bool) -> ReplyKeyboardMarkup | ReplyKeyboardRemove:
        keyboard = ReplyKeyboardBuilder()
        # Menu buttons of the features are added here.
        keyboard.button(text=self.commands.PLAN.value)
        keyboard.button(text=self.commands.GOALS.value)

        # Telegram rejects an empty reply keyboard.
        if len(list(keyboard.buttons)) == 0:
            return ReplyKeyboardRemove()

        keyboard.adjust(2)
        return keyboard.as_markup(resize_keyboard=True, one_time_keyboard=False, is_persistent=True,
                                  input_field_placeholder='Нажмите на кнопку 🔽')
