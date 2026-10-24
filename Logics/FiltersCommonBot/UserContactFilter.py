from aiogram.filters import BaseFilter
from aiogram.types import Message


class UserContactFilter(BaseFilter):
    async def __call__(self, message: Message):
        if message.contact:
            isContactUser = message.contact.user_id == message.from_user.id
            if isContactUser is True:
                return True

        await message.reply('Это не ваш контакт! '
                            '<b>Отправь свой с помощью кнопки - <u>ОТПРАВИТЬ КОНТАКТ!.</u></b>')
        return False