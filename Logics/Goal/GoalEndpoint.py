from aiogram import F

from Infractructure.Endpoint.EndpointServerAbstract import EndpointTelegramAbstract
from Logics.FiltersCommonBot.SizeMessageFilter import SizeMessageFilter
from Logics.FiltersCommonBot.UserOnboardedFilter import UserOnboardedFilter
from Logics.Goal.GoalHandler import GoalHandler
from Logics.Goal.GoalModels import GoalCallback, GoalAction, GoalStates
from Logics.Keyboard.KeyboardModels import KeyboardMarkupCommandType
from Logics.User.UserServerHandler import UserServerHandler
from Services.DataBase.Models.GoalModel import GOAL_NAME_MAX_LENGTH


class GoalEndpoint(EndpointTelegramAbstract):
    async def build(self, handler: GoalHandler, user_handler: UserServerHandler):
        self.handler = handler
        self.onboarded_filter = UserOnboardedFilter(user_handler)

    async def initialize(self):
        # Registered before the name input: the menu button interrupts the input.
        self.router.message.register(self.handler.show_goals,
                                     F.text == KeyboardMarkupCommandType.GOALS.value,
                                     self.onboarded_filter)
        self.router.message.register(self.handler.enter_goal_name,
                                     GoalStates.name,
                                     ~F.text.in_(KeyboardMarkupCommandType.values()),
                                     SizeMessageFilter(1, GOAL_NAME_MAX_LENGTH),
                                     self.onboarded_filter)

        callbacks = {
            GoalAction.LIST: self.handler.open_goals,
            GoalAction.ARCHIVE_LIST: self.handler.open_archive,
            GoalAction.CARD: self.handler.open_goal,
            GoalAction.STATISTICS: self.handler.show_statistics,
            GoalAction.NEW: self.handler.ask_new_goal_name,
            GoalAction.RENAME: self.handler.ask_goal_rename,
            GoalAction.ARCHIVE: self.handler.archive_goal,
            GoalAction.RESTORE: self.handler.restore_goal,
            GoalAction.CANCEL: self.handler.cancel_input,
        }
        for action, callback in callbacks.items():
            self.router.callback_query.register(callback, GoalCallback.filter(F.action == action),
                                                self.onboarded_filter)
