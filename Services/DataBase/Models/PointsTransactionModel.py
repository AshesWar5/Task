from datetime import datetime, UTC
from enum import Enum

from sqlalchemy import BigInteger, ForeignKey, Enum as EnumColumn
from sqlalchemy.orm import Mapped, mapped_column

from Services.DataBase.DatabaseModel import DatabaseModel
from Services.DataBase.UtcDateTime import UtcDateTime


class PointsTransactionType(str, Enum):
    ONBOARDING_BONUS = 'onboarding_bonus'


class PointsTransactionModel(DatabaseModel):
    """One change of a user's balance: positive for earned points, negative for penalties and purchases."""

    __tablename__ = 'points_transactions'

    id: Mapped[int] = mapped_column(primary_key=True)
    id_user: Mapped[int] = mapped_column(BigInteger, ForeignKey('users.id_user', ondelete='CASCADE'), index=True)
    amount: Mapped[int]
    # Stored as a string with spare length: new types do not need a migration.
    type: Mapped[PointsTransactionType] = mapped_column(
        EnumColumn(PointsTransactionType, native_enum=False, length=32))
    created_at: Mapped[datetime] = mapped_column(UtcDateTime, default=lambda: datetime.now(UTC))
