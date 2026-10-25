from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from Logics.Goal.GoalModels import GoalCallback, GoalAction
from Logics.Keyboard.Keyboard import KeyboardInline
from Services.DataBase.Models.GoalModel import GoalModel


class GoalKeyboard(KeyboardInline):
    def get_goals(self, goals: list[GoalModel]) -> InlineKeyboardMarkup:
        keyboard = InlineKeyboardBuilder()
        for goal in goals:
            keyboard.button(text=f'🎯 {goal.name}',
                            callback_data=GoalCallback(action=GoalAction.CARD, id_goal=goal.id))
        keyboard.button(text=self.commands.GOAL_NEW.value, callback_data=GoalCallback(action=GoalAction.NEW))
        keyboard.button(text=self.commands.GOAL_ARCHIVE_LIST.value,
                        callback_data=GoalCallback(action=GoalAction.ARCHIVE_LIST))
        keyboard.adjust(*[1] * len(goals), 2)
        return keyboard.as_markup()

    def get_archive(self, goals: list[GoalModel]) -> InlineKeyboardMarkup:
        keyboard = InlineKeyboardBuilder()
        for goal in goals:
            keyboard.button(text=f'📦 {goal.name}',
                            callback_data=GoalCallback(action=GoalAction.CARD, id_goal=goal.id))
        keyboard.button(text=self.commands.BACK.value, callback_data=GoalCallback(action=GoalAction.LIST))
        keyboard.adjust(1)
        return keyboard.as_markup()

    def get_goal(self, goal: GoalModel) -> InlineKeyboardMarkup:
        keyboard = InlineKeyboardBuilder()
        keyboard.button(text=self.commands.GOAL_STATISTICS.value,
                        callback_data=GoalCallback(action=GoalAction.STATISTICS, id_goal=goal.id))

        if goal.is_archived:
            keyboard.button(text=self.commands.GOAL_RESTORE.value,
                            callback_data=GoalCallback(action=GoalAction.RESTORE, id_goal=goal.id))
            keyboard.button(text=self.commands.BACK.value, callback_data=GoalCallback(action=GoalAction.ARCHIVE_LIST))
            keyboard.adjust(2, 1)
            return keyboard.as_markup()

        keyboard.button(text=self.commands.GOAL_RENAME.value,
                        callback_data=GoalCallback(action=GoalAction.RENAME, id_goal=goal.id))
        keyboard.button(text=self.commands.GOAL_ARCHIVE.value,
                        callback_data=GoalCallback(action=GoalAction.ARCHIVE, id_goal=goal.id))
        keyboard.button(text=self.commands.BACK.value, callback_data=GoalCallback(action=GoalAction.LIST))
        keyboard.adjust(2, 1, 1)
        return keyboard.as_markup()

    def get_cancel(self, id_goal: int | None) -> InlineKeyboardMarkup:
        keyboard = InlineKeyboardBuilder()
        keyboard.button(text=self.commands.CANCEL.value,
                        callback_data=GoalCallback(action=GoalAction.CANCEL, id_goal=id_goal))
        return keyboard.as_markup()
