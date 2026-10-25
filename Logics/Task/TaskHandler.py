from datetime import datetime, timedelta, UTC
from html import escape
from zoneinfo import ZoneInfo

from aiogram.exceptions import TelegramBadRequest
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup

from Infractructure.Handler.HandlerServerAbstract import HandlerTelegramAbstract
from Infractructure.HelpMethods import parse_time
from Logics.Goal.GoalServerHandler import GoalServerHandler
from Logics.Keyboard.KeyboardModels import KeyboardVariantType
from Logics.Task.TaskKeyboard import TaskKeyboard
from Logics.Task.TaskModels import TaskStates, TaskCallback, START_OPTIONS, DURATION_OPTIONS, DURATION_MIN, \
    DURATION_MAX, POINTS_OPTIONS, POINTS_MIN, POINTS_MAX, parse_duration, format_duration
from Logics.Task.TaskServerHandler import TaskServerHandler
from Logics.User.UserServerHandler import UserServerHandler
from Services.DataBase.Models.TaskModel import TaskModel

Event = Message | CallbackQuery


class TaskHandler(HandlerTelegramAbstract):
    async def build(self, task_handler: TaskServerHandler, goal_handler: GoalServerHandler,
                    user_handler: UserServerHandler):
        self.task_handler = task_handler
        self.goal_handler = goal_handler
        self.user_handler = user_handler
        self.keyboard: TaskKeyboard = await self.keyboard_factory.get(KeyboardVariantType.TASK)

        self.__back_steps = {
            TaskStates.start.state: self.__ask_name,
            TaskStates.start_custom.state: self.__ask_start,
            TaskStates.duration.state: self.__ask_start,
            TaskStates.duration_custom.state: self.__ask_duration,
            TaskStates.overlap.state: self.__ask_duration,
            TaskStates.goal.state: self.__ask_duration,
            TaskStates.points.state: self.__back_from_points,
            TaskStates.points_custom.state: self.__ask_points,
        }

    async def show_plan(self, message: Message, state: FSMContext, user_id: int):
        await state.clear()
        await message.answer(await self.__plan_text(user_id), reply_markup=self.keyboard.get_plan())

    async def open_plan(self, callback: CallbackQuery, state: FSMContext, user_id: int):
        await state.clear()
        await self.__answer_new(callback, await self.__plan_text(user_id), self.keyboard.get_plan())

    async def ask_new_task(self, callback: CallbackQuery, state: FSMContext, user_id: int):
        await state.clear()
        message = await self.__answer_new(callback, 'Как называется задача?', self.keyboard.get_name())
        await state.set_state(TaskStates.name)
        await state.update_data(question_message_id=message.message_id)

    async def enter_name(self, message: Message, state: FSMContext, user_id: int):
        name = ' '.join(message.text.split())
        if name == '':
            await message.reply('Название не может быть пустым. Напиши его ещё раз.')
            return

        await state.update_data(name=name)
        await self.__ask_start(message, state, user_id)

    async def choose_start(self, callback: CallbackQuery, callback_data: TaskCallback, state: FSMContext,
                           user_id: int):
        minutes = int(callback_data.value)
        if minutes not in START_OPTIONS:
            await callback.answer()
            return

        zone = await self.__user_zone(user_id)
        now = self.__now()
        start_at = now + timedelta(minutes=minutes)
        if start_at.astimezone(zone).date() != now.astimezone(zone).date():
            await callback.answer('Это время уже завтра, а задачу можно добавить только на сегодня.',
                                  show_alert=True)
            return

        await state.update_data(start_at=start_at.isoformat())
        await self.__ask_duration(callback, state, user_id)

    async def ask_start_custom(self, callback: CallbackQuery, state: FSMContext, user_id: int):
        await state.set_state(TaskStates.start_custom)
        await self.__show(callback, state, await self.__title(state) + 'Напиши время, например <b>10:00</b>',
                          self.keyboard.get_navigation())

    async def enter_start(self, message: Message, state: FSMContext, user_id: int):
        start_time = parse_time(message.text)
        if start_time is None:
            await message.reply('<b>Не понял время.</b> Напиши в формате ЧЧ:ММ, например <b>10:00</b>')
            return

        zone = await self.__user_zone(user_id)
        now = self.__now().astimezone(zone)
        start_at = datetime.combine(now.date(), start_time, tzinfo=zone)
        if start_at < now:
            await message.reply(f'⏳ Это время уже прошло, сейчас {now:%H:%M}. '
                                f'Задачу можно добавить только на сегодня — напиши время позже.')
            return

        await state.update_data(start_at=start_at.astimezone(UTC).isoformat())
        await self.__ask_duration(message, state, user_id)

    async def choose_duration(self, callback: CallbackQuery, callback_data: TaskCallback, state: FSMContext,
                              user_id: int):
        minutes = int(callback_data.value)
        if minutes not in DURATION_OPTIONS:
            await callback.answer()
            return

        await state.update_data(duration=minutes)
        await self.__check_overlaps(callback, state, user_id)

    async def ask_duration_custom(self, callback: CallbackQuery, state: FSMContext, user_id: int):
        await state.set_state(TaskStates.duration_custom)
        await self.__show(callback, state,
                          await self.__title(state) +
                          f'Напиши, сколько займёт: в минутах (<b>90</b>) или в часах (<b>1,5 ч</b>).\n'
                          f'От {format_duration(DURATION_MIN)} до {format_duration(DURATION_MAX)}.',
                          self.keyboard.get_navigation())

    async def enter_duration(self, message: Message, state: FSMContext, user_id: int):
        minutes = parse_duration(message.text)
        if minutes is None:
            await message.reply('<b>Не понял длительность.</b> Напиши, например, <b>90</b> или <b>1,5 ч</b>')
            return

        if minutes < DURATION_MIN or minutes > DURATION_MAX:
            await message.reply(f'Длительность должна быть от {format_duration(DURATION_MIN)} '
                                f'до {format_duration(DURATION_MAX)}.')
            return

        await state.update_data(duration=minutes)
        await self.__check_overlaps(message, state, user_id)

    async def accept_overlap(self, callback: CallbackQuery, state: FSMContext, user_id: int):
        await self.__ask_goal(callback, state, user_id)

    async def change_overlap_time(self, callback: CallbackQuery, state: FSMContext, user_id: int):
        await self.__ask_start(callback, state, user_id)

    async def choose_goal(self, callback: CallbackQuery, callback_data: TaskCallback, state: FSMContext,
                          user_id: int):
        id_goal = None if callback_data.value is None else int(callback_data.value)
        if id_goal is not None:
            goal = await self.goal_handler.get_goal(user_id, id_goal)
            if goal is None or goal.is_archived:
                await callback.answer('Цель не найдена или в архиве.', show_alert=True)
                return

        await state.update_data(id_goal=id_goal)
        await self.__ask_points(callback, state, user_id)

    async def choose_points(self, callback: CallbackQuery, callback_data: TaskCallback, state: FSMContext,
                            user_id: int):
        points = int(callback_data.value)
        if points not in POINTS_OPTIONS:
            await callback.answer()
            return

        await state.update_data(points=points)
        await self.__save(callback, state, user_id)

    async def ask_points_custom(self, callback: CallbackQuery, state: FSMContext, user_id: int):
        await state.set_state(TaskStates.points_custom)
        await self.__show(callback, state,
                          await self.__title(state) + f'Напиши число очков от {POINTS_MIN} до {POINTS_MAX}.',
                          self.keyboard.get_navigation())

    async def enter_points(self, message: Message, state: FSMContext, user_id: int):
        text = message.text.strip()
        if not text.isdigit() or not POINTS_MIN <= int(text) <= POINTS_MAX:
            await message.reply(f'Нужно целое число от {POINTS_MIN} до {POINTS_MAX}.')
            return

        await state.update_data(points=int(text))
        await self.__save(message, state, user_id)

    async def go_back(self, callback: CallbackQuery, state: FSMContext, user_id: int):
        step = self.__back_steps.get(await state.get_state())
        if step is None:
            await self.outdated_button(callback)
            return

        await step(callback, state, user_id)

    async def cancel(self, callback: CallbackQuery, state: FSMContext, user_id: int):
        await state.clear()
        await callback.message.edit_text(await self.__plan_text(user_id), reply_markup=self.keyboard.get_plan())
        await callback.answer('Создание задачи отменено')

    async def outdated_button(self, callback: CallbackQuery):
        await callback.answer('Эта кнопка уже не работает.', show_alert=True)

    async def wrong_input(self, message: Message):
        await message.reply('Выбери вариант кнопкой выше 👆')

    async def __ask_name(self, event: Event, state: FSMContext, user_id: int):
        await state.set_state(TaskStates.name)
        await self.__show(event, state, 'Как называется задача?', self.keyboard.get_name())

    async def __ask_start(self, event: Event, state: FSMContext, user_id: int):
        zone = await self.__user_zone(user_id)
        now = self.__now()
        today = now.astimezone(zone).date()
        options = [minutes for minutes in START_OPTIONS
                   if (now + timedelta(minutes=minutes)).astimezone(zone).date() == today]

        await state.set_state(TaskStates.start)
        await self.__show(event, state, await self.__title(state) + 'Когда начать?',
                          self.keyboard.get_start(options))

    async def __ask_duration(self, event: Event, state: FSMContext, user_id: int):
        await state.set_state(TaskStates.duration)
        await self.__show(event, state, await self.__title(state) + 'Сколько займёт?', self.keyboard.get_duration())

    async def __check_overlaps(self, event: Event, state: FSMContext, user_id: int):
        data = await state.get_data()
        overlaps = await self.task_handler.find_overlaps(user_id, datetime.fromisoformat(data['start_at']),
                                                         timedelta(minutes=data['duration']))
        if len(overlaps) == 0:
            await self.__ask_goal(event, state, user_id)
            return

        zone = await self.__user_zone(user_id)
        lines = '\n'.join(self.__task_line(task, zone, with_goal=True) for task in overlaps)
        await state.set_state(TaskStates.overlap)
        await self.__show(event, state,
                          await self.__title(state) + f'⚠️ <b>Пересекается по времени:</b>\n{lines}',
                          self.keyboard.get_overlap())

    async def __ask_goal(self, event: Event, state: FSMContext, user_id: int, note: str = ''):
        goals = await self.goal_handler.get_goals(user_id, is_archived=False)
        if len(goals) == 0:
            await state.update_data(id_goal=None)
            await self.__ask_points(event, state, user_id)
            return

        await state.set_state(TaskStates.goal)
        await self.__show(event, state, await self.__title(state) + note + 'К какой цели отнести?',
                          self.keyboard.get_goals(goals))

    async def __back_from_points(self, event: Event, state: FSMContext, user_id: int):
        # Without active goals the goal step is skipped on the way forward, so it is skipped back too.
        if len(await self.goal_handler.get_goals(user_id, is_archived=False)) == 0:
            await self.__ask_duration(event, state, user_id)
            return

        await self.__ask_goal(event, state, user_id)

    async def __ask_points(self, event: Event, state: FSMContext, user_id: int):
        await state.set_state(TaskStates.points)
        await self.__show(event, state, await self.__title(state) + 'Сколько очков за выполнение?',
                          self.keyboard.get_points())

    async def __save(self, event: Event, state: FSMContext, user_id: int):
        data = await state.get_data()
        task = await self.task_handler.create_task(user_id, data['name'], datetime.fromisoformat(data['start_at']),
                                                   timedelta(minutes=data['duration']), data['id_goal'],
                                                   data['points'])
        if task is None:
            await self.__ask_goal(event, state, user_id, note='⚠️ Выбранная цель удалена или в архиве.\n\n')
            return

        text = f'✅ <b>{escape(task.name)}</b>\n'
        zone = await self.__user_zone(user_id)
        start, end = task.start_at.astimezone(zone), task.end_at.astimezone(zone)
        text += f'{start:%d.%m}, {start:%H:%M}–{end:%H:%M} · {task.points} ⭐'
        if task.goal is not None:
            text += f'\n🎯 {escape(task.goal.name)}'

        await self.__show(event, state, text, self.keyboard.get_created())
        await state.clear()

    async def __show(self, event: Event, state: FSMContext, text: str, reply_markup: InlineKeyboardMarkup):
        """A button answer edits the question in place, a text answer gets the next question as a new message."""
        if isinstance(event, CallbackQuery):
            await event.message.edit_text(text, reply_markup=reply_markup)
            await event.answer()
            return

        data = await state.get_data()
        await self.__remove_buttons(event, data.get('question_message_id'))
        message = await event.answer(text, reply_markup=reply_markup)
        await state.update_data(question_message_id=message.message_id)

    async def __answer_new(self, callback: CallbackQuery, text: str, reply_markup: InlineKeyboardMarkup) -> Message:
        """Keeps the pressed message (a plan or a created task) and sends the answer under it."""
        await self.__remove_buttons(callback.message, callback.message.message_id)
        await callback.answer()
        return await callback.message.answer(text, reply_markup=reply_markup)

    async def __remove_buttons(self, message: Message, message_id: int | None):
        if message_id is None:
            return

        try:
            await message.bot.edit_message_reply_markup(chat_id=message.chat.id, message_id=message_id,
                                                        reply_markup=None)
        except TelegramBadRequest:
            # The message is already changed or deleted.
            pass

    async def __plan_text(self, user_id: int) -> str:
        zone = await self.__user_zone(user_id)
        today = self.__now().astimezone(zone).date()
        tasks = await self.task_handler.get_day_tasks(user_id, str(zone), today)

        text = f'📋 <b>План на {today:%d.%m}</b>\n'
        if len(tasks) == 0:
            return text + 'На сегодня задач пока нет.'

        # Tasks are in order of start, so the groups are in order of their first task.
        groups: dict[int | None, list[TaskModel]] = {}
        for task in tasks:
            groups.setdefault(task.id_goal, []).append(task)

        if list(groups) == [None]:
            return text + self.__task_lines(tasks, zone)

        blocks = [f'🎯 <b>{escape(goal_tasks[0].goal.name)}</b>\n{self.__task_lines(goal_tasks, zone)}'
                  for id_goal, goal_tasks in groups.items() if id_goal is not None]
        if None in groups:
            blocks.append(f'📌 <b>Без цели</b>\n{self.__task_lines(groups[None], zone)}')

        return text + '\n' + '\n\n'.join(blocks)

    async def __user_zone(self, user_id: int) -> ZoneInfo:
        user = await self.user_handler.get_user(user_id)
        return ZoneInfo(user.timezone)

    @staticmethod
    async def __title(state: FSMContext) -> str:
        data = await state.get_data()
        return f'📝 <b>{escape(data["name"])}</b>\n\n'

    @staticmethod
    def __now() -> datetime:
        return datetime.now(UTC).replace(second=0, microsecond=0)

    @staticmethod
    def __task_line(task: TaskModel, zone: ZoneInfo, with_goal: bool = False) -> str:
        start, end = task.start_at.astimezone(zone), task.end_at.astimezone(zone)
        line = f'{start:%H:%M}–{end:%H:%M}  {escape(task.name)} · {task.points} ⭐'
        if with_goal and task.goal is not None:
            line += f' · 🎯 {escape(task.goal.name)}'
        return line

    def __task_lines(self, tasks: list[TaskModel], zone: ZoneInfo) -> str:
        return '\n'.join(self.__task_line(task, zone) for task in tasks)
