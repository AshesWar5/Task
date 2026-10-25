from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

from Logics.Keyboard.Keyboard import KeyboardInline
from Logics.Welcome.WelcomeModels import OnboardingCallback, OnboardingAction, TIMEZONE_PRESETS, TIMEZONE_OFFSETS, \
    WAKE_UP_TIME_OPTIONS, REMINDER_STEP_OPTIONS, format_reminder_step_short


class WelcomeKeyboard(KeyboardInline):
    def get_timezones(self) -> InlineKeyboardMarkup:
        keyboard = InlineKeyboardBuilder()
        for timezone, label in TIMEZONE_PRESETS.items():
            keyboard.button(text=label, callback_data=OnboardingCallback(action=OnboardingAction.TIMEZONE,
                                                                         value=timezone))
        keyboard.button(text=self.commands.TIMEZONE_OTHER.value,
                        callback_data=OnboardingCallback(action=OnboardingAction.TIMEZONE_OTHER))
        keyboard.adjust(2)
        return keyboard.as_markup()

    def get_timezone_offsets(self) -> InlineKeyboardMarkup:
        keyboard = InlineKeyboardBuilder()
        for timezone, label in TIMEZONE_OFFSETS.items():
            keyboard.button(text=label, callback_data=OnboardingCallback(action=OnboardingAction.TIMEZONE,
                                                                         value=timezone))
        keyboard.adjust(4)
        keyboard.row(InlineKeyboardButton(
            text=self.commands.BACK.value,
            callback_data=OnboardingCallback(action=OnboardingAction.TIMEZONE_PRESETS).pack()))
        return keyboard.as_markup()

    def get_wake_up_times(self) -> InlineKeyboardMarkup:
        keyboard = InlineKeyboardBuilder()
        for wake_up_time in WAKE_UP_TIME_OPTIONS:
            minutes = wake_up_time.hour * 60 + wake_up_time.minute
            keyboard.button(text=f'{wake_up_time:%H:%M}',
                            callback_data=OnboardingCallback(action=OnboardingAction.WAKE_UP_TIME,
                                                             value=str(minutes)))
        keyboard.button(text=self.commands.TIME_OTHER.value,
                        callback_data=OnboardingCallback(action=OnboardingAction.WAKE_UP_TIME_OTHER))
        keyboard.adjust(3)
        return keyboard.as_markup()

    def get_reminder_steps(self) -> InlineKeyboardMarkup:
        keyboard = InlineKeyboardBuilder()
        keyboard.button(text=self.commands.ACCEPT.value,
                        callback_data=OnboardingCallback(action=OnboardingAction.STEPS_ACCEPT))
        keyboard.button(text=self.commands.EDIT.value,
                        callback_data=OnboardingCallback(action=OnboardingAction.STEPS_EDIT))
        keyboard.adjust(2)
        return keyboard.as_markup()

    def get_reminder_steps_edit(self, selected: list[int]) -> InlineKeyboardMarkup:
        keyboard = InlineKeyboardBuilder()
        for step in REMINDER_STEP_OPTIONS:
            label = format_reminder_step_short(step)
            if step in selected:
                label = f'✅ {label}'
            keyboard.button(text=label, callback_data=OnboardingCallback(action=OnboardingAction.STEP_TOGGLE,
                                                                         value=str(step)))
        keyboard.adjust(4)
        keyboard.row(InlineKeyboardButton(
            text=self.commands.DONE.value,
            callback_data=OnboardingCallback(action=OnboardingAction.STEPS_DONE).pack()))
        return keyboard.as_markup()
