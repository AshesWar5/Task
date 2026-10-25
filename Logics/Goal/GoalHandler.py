from html import escape

from aiogram.exceptions import TelegramBadRequest
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery

from Infractructure.Handler.HandlerServerAbstract import HandlerTelegramAbstract
from Logics.Goal.GoalKeyboard import GoalKeyboard
from Logics.Goal.GoalModels import GoalCallback, GoalStates, GoalOperationResult
from Logics.Goal.GoalServerHandler import GoalServerHandler
from Logics.Keyboard.KeyboardModels import KeyboardVariantType
from Services.DataBase.Models.GoalModel import GoalModel


class GoalHandler(HandlerTelegramAbstract):
    async def build(self, goal_handler: GoalServerHandler):
        self.goal_handler = goal_handler
        self.keyboard: GoalKeyboard = await self.keyboard_factory.get(KeyboardVariantType.GOAL)

    async def show_goals(self, message: Message, state: FSMContext, user_id: int):
        await state.clear()
        goals = await self.goal_handler.get_goals(user_id, is_archived=False)
        await message.answer(self.__goals_text(goals), reply_markup=self.keyboard.get_goals(goals))

    async def open_goals(self, callback: CallbackQuery, user_id: int):
        goals = await self.goal_handler.get_goals(user_id, is_archived=False)
        await callback.message.edit_text(self.__goals_text(goals), reply_markup=self.keyboard.get_goals(goals))
        await callback.answer()

    async def open_archive(self, callback: CallbackQuery, user_id: int):
        goals = await self.goal_handler.get_goals(user_id, is_archived=True)
        await callback.message.edit_text(self.__archive_text(goals), reply_markup=self.keyboard.get_archive(goals))
        await callback.answer()

    async def open_goal(self, callback: CallbackQuery, callback_data: GoalCallback, user_id: int):
        goal = await self.goal_handler.get_goal(user_id, callback_data.id_goal)
        if goal is None:
            await self.__goal_not_found(callback)
            return

        await callback.message.edit_text(self.__goal_text(goal), reply_markup=self.keyboard.get_goal(goal))
        await callback.answer()

    async def show_statistics(self, callback: CallbackQuery):
        await callback.answer('📊 Статистика появится вместе с задачами.', show_alert=True)

    async def archive_goal(self, callback: CallbackQuery, callback_data: GoalCallback, user_id: int):
        result = await self.goal_handler.set_archived(user_id, callback_data.id_goal, is_archived=True)
        if result == GoalOperationResult.NOT_FOUND:
            await self.__goal_not_found(callback)
            return

        goals = await self.goal_handler.get_goals(user_id, is_archived=False)
        await callback.message.edit_text(self.__goals_text(goals), reply_markup=self.keyboard.get_goals(goals))
        await callback.answer('📦 Цель перенесена в архив')

    async def restore_goal(self, callback: CallbackQuery, callback_data: GoalCallback, user_id: int):
        result = await self.goal_handler.set_archived(user_id, callback_data.id_goal, is_archived=False)
        if result == GoalOperationResult.NOT_FOUND:
            await self.__goal_not_found(callback)
            return

        if result == GoalOperationResult.DUPLICATE_NAME:
            await callback.answer('Уже есть активная цель с таким названием. '
                                  'Сначала переименуй одну из них.', show_alert=True)
            return

        goals = await self.goal_handler.get_goals(user_id, is_archived=True)
        await callback.message.edit_text(self.__archive_text(goals), reply_markup=self.keyboard.get_archive(goals))
        await callback.answer('♻️ Цель возвращена')

    async def ask_new_goal_name(self, callback: CallbackQuery, state: FSMContext):
        await state.set_state(GoalStates.name)
        await state.update_data(id_goal=None, question_message_id=callback.message.message_id)

        await callback.message.edit_text('Как назовём цель?', reply_markup=self.keyboard.get_cancel(None))
        await callback.answer()

    async def ask_goal_rename(self, callback: CallbackQuery, callback_data: GoalCallback, state: FSMContext,
                              user_id: int):
        goal = await self.goal_handler.get_goal(user_id, callback_data.id_goal)
        if goal is None:
            await self.__goal_not_found(callback)
            return

        await state.set_state(GoalStates.name)
        await state.update_data(id_goal=goal.id, question_message_id=callback.message.message_id)

        await callback.message.edit_text(f'✏️ Новое название для «{escape(goal.name)}»?',
                                         reply_markup=self.keyboard.get_cancel(goal.id))
        await callback.answer()

    async def cancel_input(self, callback: CallbackQuery, callback_data: GoalCallback, state: FSMContext,
                           user_id: int):
        await state.clear()

        if callback_data.id_goal is None:
            await self.open_goals(callback, user_id)
        else:
            await self.open_goal(callback, callback_data, user_id)

    async def enter_goal_name(self, message: Message, state: FSMContext, user_id: int):
        name = ' '.join(message.text.split())
        if name == '':
            await message.reply('Название не может быть пустым. Напиши его ещё раз.')
            return

        data = await state.get_data()
        id_goal: int | None = data['id_goal']

        if id_goal is None:
            result = await self.goal_handler.create_goal(user_id, name)
        else:
            result = await self.goal_handler.rename_goal(user_id, id_goal, name)

        if result == GoalOperationResult.DUPLICATE_NAME:
            await message.reply(f'Цель «{escape(name)}» уже есть. Придумай другое название.')
            return

        await state.clear()
        await self.__remove_question_buttons(message, data['question_message_id'])

        if id_goal is None:
            goals = await self.goal_handler.get_goals(user_id, is_archived=False)
            await message.answer(f'✅ Цель «{escape(name)}» создана.\n\n{self.__goals_text(goals)}',
                                 reply_markup=self.keyboard.get_goals(goals))
            return

        goal = await self.goal_handler.get_goal(user_id, id_goal)
        if result == GoalOperationResult.NOT_FOUND or goal is None:
            await message.answer('Цель не найдена.')
            return

        await message.answer(f'✅ Цель переименована.\n\n{self.__goal_text(goal)}',
                             reply_markup=self.keyboard.get_goal(goal))

    async def __goal_not_found(self, callback: CallbackQuery):
        await callback.answer('Цель не найдена.', show_alert=True)

    async def __remove_question_buttons(self, message: Message, question_message_id: int):
        try:
            await message.bot.edit_message_reply_markup(chat_id=message.chat.id, message_id=question_message_id,
                                                        reply_markup=None)
        except TelegramBadRequest:
            # The question message is already changed or deleted.
            pass

    @staticmethod
    def __goals_text(goals: list[GoalModel]) -> str:
        if len(goals) == 0:
            return ('🎯 <b>Целей пока нет.</b>\n'
                    'Цель — долгосрочное направление, к которому привязываются задачи.')

        return '🎯 <b>Твои цели</b>\nВыбери цель или создай новую.'

    @staticmethod
    def __archive_text(goals: list[GoalModel]) -> str:
        if len(goals) == 0:
            return '📦 <b>Архив пуст.</b>'

        return ('📦 <b>Архив целей</b>\n'
                '<i>Архивные цели не предлагаются для новых задач, их статистика сохраняется.</i>')

    @staticmethod
    def __goal_text(goal: GoalModel) -> str:
        if goal.is_archived:
            return f'📦 <b>{escape(goal.name)}</b>\n<i>В архиве: не предлагается для новых задач.</i>'

        return f'🎯 <b>{escape(goal.name)}</b>'
