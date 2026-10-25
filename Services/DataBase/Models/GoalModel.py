from datetime import datetime, UTC

from sqlalchemy import BigInteger, ForeignKey, String, Boolean, Index
from sqlalchemy.orm import Mapped, mapped_column

from Services.DataBase.DatabaseModel import DatabaseModel
from Services.DataBase.UtcDateTime import UtcDateTime

GOAL_NAME_MAX_LENGTH = 64


class GoalModel(DatabaseModel):
    """A long-term direction tasks are linked to. An archived goal is not offered for new tasks
    but keeps its statistics."""

    __tablename__ = 'goals'
    __table_args__ = (Index('ix_goals_id_user_is_archived', 'id_user', 'is_archived'),)

    id: Mapped[int] = mapped_column(primary_key=True)
    id_user: Mapped[int] = mapped_column(BigInteger, ForeignKey('users.id_user', ondelete='CASCADE'))
    name: Mapped[str] = mapped_column(String(GOAL_NAME_MAX_LENGTH))
    is_archived: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(UtcDateTime, default=lambda: datetime.now(UTC))
