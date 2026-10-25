from aiogram import F
from aiogram.filters import StateFilter

from Infractructure.Endpoint.EndpointServerAbstract import EndpointTelegramAbstract
from Logics.FiltersCommonBot.SizeMessageFilter import SizeMessageFilter
from Logics.FiltersCommonBot.UserOnboardedFilter import UserOnboardedFilter
from Logics.Keyboard.KeyboardModels import KeyboardMarkupCommandType
from Logics.Task.TaskHandler import TaskHandler
from Logics.Task.TaskModels import TaskCallback, TaskAction, TaskStates
from Logics.User.UserServerHandler import UserServerHandler
from Services.DataBase.Models.TaskModel import TASK_NAME_MAX_LENGTH


class TaskEndpoint(EndpointTelegramAbstract):
    async def build(self, handler: TaskHandler, user_handler: UserServerHandler):
        self.handler = handler
        self.onboarded_filter = UserOnboardedFilter(user_handler)

    async def initialize(self):
        # Registered before the text inputs: the menu button interrupts the dialog.
        self.router.message.register(self.handler.show_plan,
                                     F.text == KeyboardMarkupCommandType.PLAN.value,
                                     self.onboarded_filter)

        not_menu_button = ~F.text.in_(KeyboardMarkupCommandType.values())
        self.router.message.register(self.handler.enter_name,
                                     TaskStates.name, not_menu_button,
                                     SizeMessageFilter(1, TASK_NAME_MAX_LENGTH),
                                     self.onboarded_filter)
        text_inputs = {
            TaskStates.start_custom: self.handler.enter_start,
            TaskStates.duration_custom: self.handler.enter_duration,
            TaskStates.points_custom: self.handler.enter_points,
        }
        for state, handler in text_inputs.items():
            self.router.message.register(handler, state, F.text, not_menu_button, self.onboarded_filter)
        # Only the button steps: a failed filter of a text input already answered the user.
        self.router.message.register(self.handler.wrong_input,
                                     StateFilter(TaskStates.start, TaskStates.duration, TaskStates.overlap,
                                                 TaskStates.goal, TaskStates.points),
                                     not_menu_button)

        self.router.callback_query.register(self.handler.open_plan, TaskCallback.filter(F.action == TaskAction.PLAN),
                                            self.onboarded_filter)
        self.router.callback_query.register(self.handler.ask_new_task, TaskCallback.filter(F.action == TaskAction.NEW),
                                            self.onboarded_filter)

        steps = {
            TaskAction.START: (self.handler.choose_start, TaskStates.start),
            TaskAction.START_CUSTOM: (self.handler.ask_start_custom, TaskStates.start),
            TaskAction.DURATION: (self.handler.choose_duration, TaskStates.duration),
            TaskAction.DURATION_CUSTOM: (self.handler.ask_duration_custom, TaskStates.duration),
            TaskAction.OVERLAP_ADD: (self.handler.accept_overlap, TaskStates.overlap),
            TaskAction.OVERLAP_CHANGE_TIME: (self.handler.change_overlap_time, TaskStates.overlap),
            TaskAction.GOAL: (self.handler.choose_goal, TaskStates.goal),
            TaskAction.POINTS: (self.handler.choose_points, TaskStates.points),
            TaskAction.POINTS_CUSTOM: (self.handler.ask_points_custom, TaskStates.points),
            TaskAction.BACK: (self.handler.go_back, StateFilter(TaskStates)),
            TaskAction.CANCEL: (self.handler.cancel, StateFilter(TaskStates)),
        }
        for action, (handler, state) in steps.items():
            self.router.callback_query.register(handler, TaskCallback.filter(F.action == action), state,
                                                self.onboarded_filter)

        # Buttons of a finished or restarted dialog: registered last, after all handlers above.
        self.router.callback_query.register(self.handler.outdated_button, TaskCallback.filter())
