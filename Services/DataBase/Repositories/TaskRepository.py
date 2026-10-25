from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from Services.DataBase.Models.TaskModel import TaskModel, TaskStatus
from Services.DataBase.Repositories.RepositoryAbstract import RepositoryAbstract


class TaskRepository(RepositoryAbstract[TaskModel]):
    model = TaskModel

    async def list_starting_between(self, id_user: int, start: datetime, end: datetime,
                                    statuses: tuple[TaskStatus, ...] | None = None) -> list[TaskModel]:
        """Tasks that start in [start, end), in order of start, with their goals."""
        query = (select(TaskModel)
                 .options(selectinload(TaskModel.goal))
                 .where(TaskModel.id_user == id_user, TaskModel.start_at >= start, TaskModel.start_at < end)
                 .order_by(TaskModel.start_at, TaskModel.id))
        if statuses is not None:
            query = query.where(TaskModel.status.in_(statuses))

        result = await self.session.execute(query)
        return list(result.scalars())
