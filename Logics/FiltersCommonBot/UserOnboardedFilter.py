from aiogram.filters import BaseFilter
from aiogram.types import Message, CallbackQuery

from Logics.Telegram.TelegramConfig import TelegramCommandConfig
from Logics.User.UserServerHandler import UserServerHandler


class UserOnboardedFilter(BaseFilter):
    """Passes only users who have finished onboarding."""

    def __init__(self, user_handler: UserServerHandler, message: str = None):
        self.__user_handler = user_handler

        if message is None:
            self.__message = f'Сначала давай настроимся — /{TelegramCommandConfig.start}'
        else:
            self.__message = message

    async def __call__(self, event: Message | CallbackQuery, user_id: int) -> bool:
        if await self.__user_handler.get_user(user_id) is not None:
            return True

        if isinstance(event, CallbackQuery):
            await event.answer(self.__message, show_alert=True)
        else:
            await event.answer(self.__message)
        return False
