from aiogram.types import Message

from Infractructure.Handler.HandlerServerAbstract import HandlerTelegramAbstract
from Logics.Keyboard.KeyboardModels import KeyboardVariantType
from Logics.MenuMain.MenuMainKeyboard import MenuMainKeyboard

class MenuMainHandler(HandlerTelegramAbstract):
    async def build(self):
        self.menu_keyboard: MenuMainKeyboard =\
            await self.keyboard_factory.get(KeyboardVariantType.MENU_MAIN)

    async def show_menu(self, message: Message, is_user_admin: bool):
        keyboard = self.menu_keyboard.get_menu(is_user_admin)
        await message.reply('Главное меню: 🔽', reply_markup=keyboard)