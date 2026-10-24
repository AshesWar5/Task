from aiogram import Bot

from Infractructure.DataBaseModel import DataBaseModel
from Infractructure.Handler.HandlerServerAbstract import HandlerServerAbstract
from Logics.Notification.NotificationEventsResponses import TelegramNotificationSendEvent
from Logics.Telegram.TelegramModels import TelegramMessageEffectType


class NotificationHandler(HandlerServerAbstract):
    async def build(self, bot: Bot):
        self.__bot = bot

    async def send_notification(self, event: TelegramNotificationSendEvent) -> DataBaseModel:
        try:
            if event.message_effect_id is None:
                await self.__bot.send_message(event.id_user, f'{event.header}\n{event.description}')
            else:
                message_effect_id = TelegramMessageEffectType[event.message_effect_id]
                await self.__bot.send_message(event.id_user, f'{event.header}\n{event.description}',
                                              message_effect_id=message_effect_id.value)
            return DataBaseModel(True, 'Ok')
        except Exception as e:
            self.debug(f'Error sending notification: {str(e)}')
            return DataBaseModel(False, str(e))