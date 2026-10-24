from aiogram.filters import BaseFilter
from aiogram.types import Message

from Logics.User.UserRoleType import UserRoleType

class UserCheckRoleFilter(BaseFilter):
    def __init__(self, role_min: UserRoleType, message:str=None):
        self.__role_min = role_min

        if message is None:
            self.__message = 'Недостаточно прав для этого действия.'
        else:
            self.__message = message

    async def __call__(self, message: Message, user_role: UserRoleType) -> bool:
        if user_role < self.__role_min:
            await message.answer(self.__message)
            return False

        return True
