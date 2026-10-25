from datetime import datetime, time, timedelta, UTC

from sqlalchemy import BigInteger, String, Time, JSON, Interval, Boolean
from sqlalchemy.orm import Mapped, mapped_column

from Services.DataBase.DatabaseModel import DatabaseModel
from Services.DataBase.UtcDateTime import UtcDateTime


class UserModel(DatabaseModel):
    """A user who has finished onboarding, with all personal settings."""

    __tablename__ = 'users'

    id_user: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=False)
    # IANA name, e.g. Europe/Moscow.
    timezone: Mapped[str] = mapped_column(String(64))
    wake_up_time: Mapped[time] = mapped_column(Time)
    evening_summary_time: Mapped[time] = mapped_column(Time)
    # Minutes relative to the start of a task: [-10, 0, 5, 15].
    reminder_steps: Mapped[list[int]] = mapped_column(JSON)
    late_threshold: Mapped[timedelta] = mapped_column(Interval)
    ignore_penalty: Mapped[int]
    purchases_per_day: Mapped[int]
    timer_milestones: Mapped[bool] = mapped_column(Boolean)
    balance: Mapped[int] = mapped_column(default=0)
    created_at: Mapped[datetime] = mapped_column(UtcDateTime, default=lambda: datetime.now(UTC))
