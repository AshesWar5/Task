from aiogram.filters import BaseFilter
from aiogram.types import Message

from Infractructure import HelpMethods

class NumberCheckFilter(BaseFilter):
    async def __call__(self, message: Message) -> bool:
        is_number, number = HelpMethods.is_number(message.text)
        if is_number is False:
            await message.reply("Укажите число.")

        return is_number
