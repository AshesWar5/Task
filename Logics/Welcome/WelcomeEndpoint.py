from aiogram import F
from aiogram.filters import Command

from Infractructure.Endpoint.EndpointServerAbstract import EndpointTelegramAbstract
from Logics.Telegram.TelegramConfig import TelegramCommandConfig
from Logics.Welcome.WelcomeHandler import WelcomeHandler
from Logics.Welcome.WelcomeModels import OnboardingCallback, OnboardingAction, OnboardingStates


class WelcomeEndpoint(EndpointTelegramAbstract):
    async def build(self, handler: WelcomeHandler):
        self.handler = handler

    async def initialize(self):
        self.router.message.register(self.handler.start,
                                     Command(commands=[TelegramCommandConfig.start]))

        self.router.callback_query.register(self.handler.show_timezone_offsets,
                                            OnboardingCallback.filter(F.action == OnboardingAction.TIMEZONE_OTHER),
                                            OnboardingStates.timezone)
        self.router.callback_query.register(self.handler.show_timezone_presets,
                                            OnboardingCallback.filter(F.action == OnboardingAction.TIMEZONE_PRESETS),
                                            OnboardingStates.timezone)
        self.router.callback_query.register(self.handler.choose_timezone,
                                            OnboardingCallback.filter(F.action == OnboardingAction.TIMEZONE),
                                            OnboardingStates.timezone)

        self.router.callback_query.register(self.handler.choose_wake_up_time,
                                            OnboardingCallback.filter(F.action == OnboardingAction.WAKE_UP_TIME),
                                            OnboardingStates.wake_up_time)
        self.router.callback_query.register(self.handler.ask_wake_up_time_custom,
                                            OnboardingCallback.filter(
                                                F.action == OnboardingAction.WAKE_UP_TIME_OTHER),
                                            OnboardingStates.wake_up_time)
        self.router.message.register(self.handler.enter_wake_up_time,
                                     OnboardingStates.wake_up_time_custom)

        self.router.callback_query.register(self.handler.edit_reminder_steps,
                                            OnboardingCallback.filter(F.action == OnboardingAction.STEPS_EDIT),
                                            OnboardingStates.reminder_steps)
        self.router.callback_query.register(self.handler.toggle_reminder_step,
                                            OnboardingCallback.filter(F.action == OnboardingAction.STEP_TOGGLE),
                                            OnboardingStates.reminder_steps)
        self.router.callback_query.register(self.handler.finish_edit_reminder_steps,
                                            OnboardingCallback.filter(F.action == OnboardingAction.STEPS_DONE),
                                            OnboardingStates.reminder_steps)
        self.router.callback_query.register(self.handler.accept_reminder_steps,
                                            OnboardingCallback.filter(F.action == OnboardingAction.STEPS_ACCEPT),
                                            OnboardingStates.reminder_steps)

        # Buttons of a finished or restarted onboarding: registered last, after all handlers above.
        self.router.callback_query.register(self.handler.outdated_button, OnboardingCallback.filter())
