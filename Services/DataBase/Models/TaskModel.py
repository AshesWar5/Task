from datetime import datetime, timedelta, UTC
from enum import Enum

from sqlalchemy import BigInteger, ForeignKey, String, Interval, Index, Enum as EnumColumn
from sqlalchemy.orm import Mapped, mapped_column, relationship

from Services.DataBase.DatabaseModel import DatabaseModel
from Services.DataBase.Models.GoalModel import GoalModel
from Services.DataBase.UtcDateTime import UtcDateTime

TASK_NAME_MAX_LENGTH = 128


class TaskStatus(str, Enum):
    PLANNED = 'planned'
    IN_PROGRESS = 'in_progress'
    DONE = 'done'
    FAILED = 'failed'
    POSTPONED = 'postponed'
    CANCELLED = 'cancelled'
    IGNORED = 'ignored'


class TaskModel(DatabaseModel):
    """A task of a day: what to do, when it starts, how long it takes and how many points it gives."""

    __tablename__ = 'tasks'
    __table_args__ = (Index('ix_tasks_id_user_start_at', 'id_user', 'start_at'),)

    id: Mapped[int] = mapped_column(primary_key=True)
    id_user: Mapped[int] = mapped_column(BigInteger, ForeignKey('users.id_user', ondelete='CASCADE'))
    id_goal: Mapped[int | None] = mapped_column(ForeignKey('goals.id'), index=True)
    name: Mapped[str] = mapped_column(String(TASK_NAME_MAX_LENGTH))
    start_at: Mapped[datetime] = mapped_column(UtcDateTime)
    duration: Mapped[timedelta] = mapped_column(Interval)
    points: Mapped[int]
    # Stored as a string with spare length: new statuses do not need a migration.
    status: Mapped[TaskStatus] = mapped_column(EnumColumn(TaskStatus, native_enum=False, length=32),
                                               default=TaskStatus.PLANNED)
    created_at: Mapped[datetime] = mapped_column(UtcDateTime, default=lambda: datetime.now(UTC))

    # Loaded explicitly with selectinload: a lazy load outside the unit of work raises.
    goal: Mapped[GoalModel | None] = relationship(lazy='raise')

    @property
    def end_at(self) -> datetime:
        return self.start_at + self.duration
