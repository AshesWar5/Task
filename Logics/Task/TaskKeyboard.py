from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

from Logics.Keyboard.Keyboard import KeyboardInline
from Logics.Task.TaskModels import TaskCallback, TaskAction, DURATION_OPTIONS, POINTS_OPTIONS, format_duration
from Services.DataBase.Models.GoalModel import GoalModel


class TaskKeyboard(KeyboardInline):
    def get_plan(self) -> InlineKeyboardMarkup:
        keyboard = InlineKeyboardBuilder()
        keyboard.button(text=self.commands.TASK_NEW.value, callback_data=TaskCallback(action=TaskAction.NEW))
        return keyboard.as_markup()

    def get_name(self) -> InlineKeyboardMarkup:
        keyboard = InlineKeyboardBuilder()
        keyboard.button(text=self.commands.CANCEL.value, callback_data=TaskCallback(action=TaskAction.CANCEL))
        return keyboard.as_markup()

    def get_start(self, start_options: list[int]) -> InlineKeyboardMarkup:
        """start_options: minutes from now that still fall on today."""
        keyboard = InlineKeyboardBuilder()
        for minutes in start_options:
            text = self.commands.START_NOW.value if minutes == 0 else f'Через {format_duration(minutes)}'
            keyboard.button(text=text, callback_data=TaskCallback(action=TaskAction.START, value=str(minutes)))
        keyboard.button(text=self.commands.TIME_INPUT.value,
                        callback_data=TaskCallback(action=TaskAction.START_CUSTOM))
        keyboard.adjust(2)
        return self.__with_navigation(keyboard)

    def get_duration(self) -> InlineKeyboardMarkup:
        keyboard = InlineKeyboardBuilder()
        for minutes in DURATION_OPTIONS:
            keyboard.button(text=format_duration(minutes),
                            callback_data=TaskCallback(action=TaskAction.DURATION, value=str(minutes)))
        keyboard.button(text=self.commands.CUSTOM.value, callback_data=TaskCallback(action=TaskAction.DURATION_CUSTOM))
        keyboard.adjust(4)
        return self.__with_navigation(keyboard)

    def get_overlap(self) -> InlineKeyboardMarkup:
        keyboard = InlineKeyboardBuilder()
        keyboard.button(text=self.commands.OVERLAP_ADD.value, callback_data=TaskCallback(action=TaskAction.OVERLAP_ADD))
        keyboard.button(text=self.commands.OVERLAP_CHANGE_TIME.value,
                        callback_data=TaskCallback(action=TaskAction.OVERLAP_CHANGE_TIME))
        keyboard.adjust(1)
        return self.__with_navigation(keyboard)

    def get_goals(self, goals: list[GoalModel]) -> InlineKeyboardMarkup:
        keyboard = InlineKeyboardBuilder()
        keyboard.button(text=self.commands.NO_GOAL.value, callback_data=TaskCallback(action=TaskAction.GOAL))
        for goal in goals:
            keyboard.button(text=f'🎯 {goal.name}',
                            callback_data=TaskCallback(action=TaskAction.GOAL, value=str(goal.id)))
        keyboard.adjust(1)
        return self.__with_navigation(keyboard)

    def get_points(self) -> InlineKeyboardMarkup:
        keyboard = InlineKeyboardBuilder()
        for points in POINTS_OPTIONS:
            keyboard.button(text=str(points), callback_data=TaskCallback(action=TaskAction.POINTS, value=str(points)))
        keyboard.button(text=self.commands.CUSTOM.value, callback_data=TaskCallback(action=TaskAction.POINTS_CUSTOM))
        keyboard.adjust(4)
        return self.__with_navigation(keyboard)

    def get_navigation(self) -> InlineKeyboardMarkup:
        """For a question answered with text: only back and cancel."""
        return self.__with_navigation(InlineKeyboardBuilder())

    def get_created(self) -> InlineKeyboardMarkup:
        keyboard = InlineKeyboardBuilder()
        keyboard.button(text=self.commands.TASK_MORE.value, callback_data=TaskCallback(action=TaskAction.NEW))
        keyboard.button(text=self.commands.TO_PLAN.value, callback_data=TaskCallback(action=TaskAction.PLAN))
        keyboard.adjust(2)
        return keyboard.as_markup()

    def __with_navigation(self, keyboard: InlineKeyboardBuilder) -> InlineKeyboardMarkup:
        keyboard.row(InlineKeyboardButton(text=self.commands.STEP_BACK.value,
                                          callback_data=TaskCallback(action=TaskAction.BACK).pack()),
                     InlineKeyboardButton(text=self.commands.CANCEL.value,
                                          callback_data=TaskCallback(action=TaskAction.CANCEL).pack()))
        return keyboard.as_markup()
