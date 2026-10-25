import re
from datetime import time

from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery

from Infractructure.Handler.HandlerServerAbstract import HandlerTelegramAbstract
from Logics.Keyboard.KeyboardModels import KeyboardVariantType
from Logics.MenuMain.MenuMainHandler import MenuMainHandler
from Logics.Telegram.TelegramConfig import TelegramCommandConfig
from Logics.User.UserServerHandler import UserServerHandler
from Logics.User.UserSettingsDefaults import UserSettingsDefaults
from Logics.Welcome.WelcomeKeyboard import WelcomeKeyboard
from Logics.Welcome.WelcomeModels import OnboardingStates, OnboardingCallback, TIMEZONE_PRESETS, TIMEZONE_OFFSETS, \
    REMINDER_STEP_OPTIONS


class WelcomeHandler(HandlerTelegramAbstract):
    __time_pattern = re.compile(r'^\s*(\d{1,2})[:.](\d{2})\s*$')

    async def build(self, name_project: str, user_handler: UserServerHandler, menu_main_handler: MenuMainHandler):
        self.name_project = name_project
        self.user_handler = user_handler
        self.menu_main_handler = menu_main_handler
        self.keyboard: WelcomeKeyboard = await self.keyboard_factory.get(KeyboardVariantType.WELCOME)

    async def start(self, message: Message, state: FSMContext, user_id: int, is_user_admin: bool):
        await state.clear()

        if await self.user_handler.get_user(user_id) is not None:
            await self.menu_main_handler.show_menu(message, is_user_admin)
            return

        await state.set_state(OnboardingStates.timezone)
        await message.answer(f'👋 Привет! Я {self.name_project} — помогаю держать время и задачи под контролем.\n'
                             f'Давай настроимся, это займёт минуту.\n\n'
                             f'🌍 Твой часовой пояс?',
                             reply_markup=self.keyboard.get_timezones())

    async def show_timezone_offsets(self, callback: CallbackQuery):
        await callback.message.edit_reply_markup(reply_markup=self.keyboard.get_timezone_offsets())
        await callback.answer()

    async def show_timezone_presets(self, callback: CallbackQuery):
        await callback.message.edit_reply_markup(reply_markup=self.keyboard.get_timezones())
        await callback.answer()

    async def choose_timezone(self, callback: CallbackQuery, callback_data: OnboardingCallback, state: FSMContext):
        timezone = callback_data.value
        label = TIMEZONE_PRESETS.get(timezone) or TIMEZONE_OFFSETS.get(timezone)
        if label is None:
            await callback.answer('Неизвестный часовой пояс.', show_alert=True)
            return

        await state.update_data(timezone=timezone)
        await self.__close_question(callback, label)

        await state.set_state(OnboardingStates.wake_up_time)
        await callback.message.answer('⏰ Во сколько ты обычно встаёшь?',
                                      reply_markup=self.keyboard.get_wake_up_times())

    async def choose_wake_up_time(self, callback: CallbackQuery, callback_data: OnboardingCallback,
                                  state: FSMContext):
        minutes = int(callback_data.value)
        wake_up_time = time(minutes // 60, minutes % 60)

        await self.__close_question(callback, f'{wake_up_time:%H:%M}')
        await self.__ask_reminder_steps(callback.message, state, wake_up_time)

    async def ask_wake_up_time_custom(self, callback: CallbackQuery, state: FSMContext):
        await self.__close_question(callback, self.keyboard.commands.TIME_OTHER.value)

        await state.set_state(OnboardingStates.wake_up_time_custom)
        await callback.message.answer('Напиши время, например <b>06:45</b>')

    async def enter_wake_up_time(self, message: Message, state: FSMContext):
        wake_up_time = self.__parse_time(message.text or '')
        if wake_up_time is None:
            await message.reply('<b>Не понял время.</b> Напиши в формате ЧЧ:ММ, например <b>06:45</b>')
            return

        await self.__ask_reminder_steps(message, state, wake_up_time)

    async def edit_reminder_steps(self, callback: CallbackQuery, state: FSMContext):
        data = await state.get_data()
        await callback.message.edit_text('✏️ Отметь, когда напоминать о задаче.\n'
                                         '<i>Минуты считаются от начала задачи.</i>',
                                         reply_markup=self.keyboard.get_reminder_steps_edit(data['reminder_steps']))
        await callback.answer()

    async def toggle_reminder_step(self, callback: CallbackQuery, callback_data: OnboardingCallback,
                                   state: FSMContext):
        step = int(callback_data.value)
        if step not in REMINDER_STEP_OPTIONS:
            await callback.answer()
            return

        data = await state.get_data()
        steps: set[int] = set(data['reminder_steps'])
        steps.symmetric_difference_update({step})
        await state.update_data(reminder_steps=sorted(steps))

        await callback.message.edit_reply_markup(reply_markup=self.keyboard.get_reminder_steps_edit(sorted(steps)))
        await callback.answer()

    async def finish_edit_reminder_steps(self, callback: CallbackQuery, state: FSMContext):
        data = await state.get_data()
        steps: list[int] = data['reminder_steps']
        if len(steps) == 0:
            await callback.answer('Отметь хотя бы один шаг.', show_alert=True)
            return

        await callback.message.edit_text(self.__reminder_steps_text('🔔 Твоя лестница напоминаний:', steps),
                                         reply_markup=self.keyboard.get_reminder_steps())
        await callback.answer()

    async def accept_reminder_steps(self, callback: CallbackQuery, state: FSMContext, user_id: int,
                                    is_user_admin: bool):
        data = await state.get_data()
        wake_up_time = time(data['wake_up_time'] // 60, data['wake_up_time'] % 60)

        await self.__close_question(callback, self.keyboard.commands.ACCEPT.value)
        is_created = await self.user_handler.complete_onboarding(user_id, data['timezone'], wake_up_time,
                                                                 data['reminder_steps'])
        await state.clear()

        if is_created is False:
            await self.menu_main_handler.show_menu(callback.message, is_user_admin)
            return

        await callback.message.answer(f'🎉 Готово! Начисляю <b>{UserSettingsDefaults.onboarding_bonus} очков</b> '
                                      f'за старт.\n'
                                      f'Каждое утро в {wake_up_time:%H:%M} спрошу план на день. '
                                      f'Меню — /{TelegramCommandConfig.menu_main}')

    async def outdated_button(self, callback: CallbackQuery):
        await callback.answer(f'Эта кнопка уже не работает. Начать настройку заново — '
                              f'/{TelegramCommandConfig.start}', show_alert=True)

    async def __ask_reminder_steps(self, message: Message, state: FSMContext, wake_up_time: time):
        steps = list(UserSettingsDefaults.reminder_steps)
        # FSM data is kept JSON-friendly for RedisStorage.
        await state.update_data(wake_up_time=wake_up_time.hour * 60 + wake_up_time.minute, reminder_steps=steps)

        await state.set_state(OnboardingStates.reminder_steps)
        await message.answer(self.__reminder_steps_text('🔔 Как напоминать о задаче? Предлагаю такую лестницу:',
                                                        steps),
                             reply_markup=self.keyboard.get_reminder_steps())

    async def __close_question(self, callback: CallbackQuery, answer: str):
        """Removes the buttons of the answered question and shows the chosen answer under it."""
        await callback.message.edit_text(f'{callback.message.html_text}\n\n➡️ <b>{answer}</b>')
        await callback.answer()

    def __parse_time(self, text: str) -> time | None:
        match = self.__time_pattern.match(text)
        if match is None:
            return None

        hours, minutes = int(match.group(1)), int(match.group(2))
        if hours > 23 or minutes > 59:
            return None

        return time(hours, minutes)

    @staticmethod
    def __reminder_steps_text(title: str, steps: list[int]) -> str:
        lines = [title]
        for index, step in enumerate(steps):
            if step < 0:
                lines.append(f'• за {-step} мин до начала')
            elif step == 0:
                lines.append('• в момент начала')
            elif index == len(steps) - 1 and index > 0 and steps[index - 1] > 0:
                lines.append(f'• через {step} мин — настойчиво')
            else:
                lines.append(f'• через {step} мин, если не начал')

        return '\n'.join(lines)
