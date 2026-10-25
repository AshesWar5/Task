from datetime import time

from sqlalchemy.exc import IntegrityError

from Infractructure.Handler.HandlerServerAbstract import HandlerServerAbstract
from Logics.User.UserSettingsDefaults import UserSettingsDefaults
from Services.DataBase.Models.PointsTransactionModel import PointsTransactionModel, PointsTransactionType
from Services.DataBase.Models.UserModel import UserModel


class UserServerHandler(HandlerServerAbstract):
    async def get_user(self, id_user: int) -> UserModel | None:
        async with self.databaseFactory.unit_of_work() as uow:
            return await uow.users.get(id_user)

    async def complete_onboarding(self, id_user: int, timezone: str, wake_up_time: time,
                                  reminder_steps: list[int]) -> bool:
        """Creates the user with the onboarding bonus. Returns False if the user already exists:
        a repeated call changes nothing and does not give the bonus twice."""
        bonus = UserSettingsDefaults.onboarding_bonus

        try:
            async with self.databaseFactory.unit_of_work() as uow:
                if await uow.users.get(id_user) is not None:
                    return False

                await uow.users.add(UserModel(
                    id_user=id_user,
                    timezone=timezone,
                    wake_up_time=wake_up_time,
                    evening_summary_time=UserSettingsDefaults.evening_summary_time,
                    reminder_steps=sorted(reminder_steps),
                    late_threshold=UserSettingsDefaults.late_threshold,
                    ignore_penalty=UserSettingsDefaults.ignore_penalty,
                    purchases_per_day=UserSettingsDefaults.purchases_per_day,
                    timer_milestones=UserSettingsDefaults.timer_milestones,
                    balance=bonus))
                await uow.points.add(PointsTransactionModel(id_user=id_user, amount=bonus,
                                                            type=PointsTransactionType.ONBOARDING_BONUS))
        except IntegrityError:
            # A parallel call has created the user first.
            self.warning(f'user {id_user} is already created')
            return False

        self.info(f'user {id_user} finished onboarding')
        return True
