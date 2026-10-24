from aiogram.filters import BaseFilter
from aiogram.types import Message

class TextInListFilter(BaseFilter):
    def __init__(self, text_list: list[str],
                 error='Не допустимый текст сообщения.'):
        self.text_list = text_list
        self.error = error

    async def __call__(self, message: Message) -> bool:
        result = message.text in self.text_list
        if result is False:
            await message.reply(f'<b>{self.error}</b>')

        return result