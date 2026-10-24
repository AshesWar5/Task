import re

from aiogram.filters import BaseFilter
from aiogram.types import Message

class UrlFilter(BaseFilter):
    def __init__(self, allow_urls: bool = True):
        self.allow_urls = allow_urls

    async def __call__(self, message: Message) -> bool:
        # Регулярное выражение для поиска URL
        url_pattern = re.compile(r'https?://(?:[-\w.]|(?:%[\da-fA-F]{2}))+')
        has_url = bool(url_pattern.search(message.text or ""))
        if has_url is False and self.allow_urls is True:
            await message.reply("<b>Сообщение содержит неправильный URL.</b>")

        return has_url == self.allow_urls
