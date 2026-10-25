from datetime import datetime, date, time, timedelta
from zoneinfo import ZoneInfo

from Infractructure.Handler.HandlerServerAbstract import HandlerServerAbstract
from Services.DataBase.Models.TaskModel import TaskModel, TaskStatus

# Statuses of tasks that still take their time in the day.
ACTIVE_STATUSES = (TaskStatus.PLANNED, TaskStatus.IN_PROGRESS)


class TaskServerHandler(HandlerServerAbstract):
    async def get_day_tasks(self, id_user: int, timezone: str, day: date) -> list[TaskModel]:
        """Tasks that start on the day in the user's timezone."""
        zone = ZoneInfo(timezone)
        start = datetime.combine(day, time(), tzinfo=zone)
        end = datetime.combine(day + timedelta(days=1), time(), tzinfo=zone)

        async with self.databaseFactory.unit_of_work() as uow:
            return await uow.tasks.list_starting_between(id_user, start, end)

    async def find_overlaps(self, id_user: int, start_at: datetime, duration: timedelta) -> list[TaskModel]:
        end_at = start_at + duration

        async with self.databaseFactory.unit_of_work() as uow:
            # A task that started up to a day earlier can still be running.
            tasks = await uow.tasks.list_starting_between(id_user, start_at - timedelta(days=1), end_at,
                                                          ACTIVE_STATUSES)

        return [task for task in tasks if task.end_at > start_at]

    async def create_task(self, id_user: int, name: str, start_at: datetime, duration: timedelta,
                          id_goal: int | None, points: int) -> TaskModel | None:
        """Returns None if the goal is not found or archived: it could change while the dialog was open."""
        async with self.databaseFactory.unit_of_work() as uow:
            goal = None
            if id_goal is not None:
                goal = await uow.goals.get_for_user(id_goal, id_user)
                if goal is None or goal.is_archived:
                    return None

            # The goal is set as an object: the returned task has it loaded.
            task = await uow.tasks.add(TaskModel(id_user=id_user, goal=goal, name=name, start_at=start_at,
                                                 duration=duration, points=points))

        self.info(f'user {id_user} created task {task.id}')
        return task
