from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

from Logics.Keyboard.Keyboard import KeyboardMarkup


class OtherKeyboard(KeyboardMarkup):
    def initialize(self):
        self.contact = ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text='Отправить свой контакт', request_contact=True)]
            ],
            resize_keyboard=True,
            one_time_keyboard=True,
            is_persistent=True,
            input_field_placeholder='Нажмите на кнопку 🔽')

        self.yes_no = ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text=self.commands.ANSWER_YES.value)],
                [KeyboardButton(text=self.commands.ANSWER_NO.value)]
            ],
            resize_keyboard=True,
            one_time_keyboard=True,
            is_persistent=True,
            input_field_placeholder='Выберите один из вариантов 🔽')

        self.cancel = ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text=self.commands.CANCEL.value)],
            ],
            resize_keyboard=True,
            one_time_keyboard=True,
            is_persistent=True,
            input_field_placeholder='Выберите один из вариантов 🔽')