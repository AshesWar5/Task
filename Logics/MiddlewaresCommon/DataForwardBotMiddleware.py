from typing import Callable, Dict, Any, Awaitable

from aiogram import BaseMiddleware
from aiogram.types import Update, User

from Logics.User.UserRoleType import UserRoleType

class DataForwardBotMiddleware(BaseMiddleware):
    async def __call__(self, handler: Callable[[Update, Dict[str, Any]], Awaitable[Any]], event: Update,
                       data: Dict[str, Any]) -> Any:
        user: User = data['event_from_user']
        # Roles are not stored yet, so every user gets the USER role.
        user_role = UserRoleType.USER

        data['is_user_admin'] = user_role == UserRoleType.ADMIN
        data['user_role'] = user_role
        data['user_id'] = user.id
        return await handler(event, data)
