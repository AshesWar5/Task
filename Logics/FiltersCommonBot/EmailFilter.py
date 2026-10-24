import re

from aiogram.filters import BaseFilter
from aiogram.types import Message

# Регулярное выражение для проверки email
EMAIL_REGEX = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"

class EmailFilter(BaseFilter):
    def __init__(self):
        self.regex = re.compile(EMAIL_REGEX)

    async def __call__(self, message: Message) -> bool:
        result = bool(self.regex.match(message.text))
        if result is False:
            await message.reply("<b>Адрес электронной почты введён не верно.</b>")

        return result