from aiogram.filters import BaseFilter
from aiogram.types import Message


class SizeMessageFilter(BaseFilter):
    def __init__(self, min: int, max: int):
        self.min = min
        self.max = max

    async def __call__(self, message: Message):
        try:
            if len(message.text) < self.min:
                await message.reply(f'Минимальное количество символов: {self.min}')
                return False
            elif len(message.text) > self.max:
                    await message.reply(f'Максимальное количество символов: {self.max}')
                    return False

            return True

        except:
            await message.reply(f'<u><b>Тип сообщения должен быть: текстом!</b></u>')
            return False