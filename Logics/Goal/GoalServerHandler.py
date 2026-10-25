from Infractructure.Handler.HandlerServerAbstract import HandlerServerAbstract
from Logics.Goal.GoalModels import GoalOperationResult
from Services.DataBase.IUnitOfWork import IUnitOfWork
from Services.DataBase.Models.GoalModel import GoalModel


class GoalServerHandler(HandlerServerAbstract):
    async def get_goals(self, id_user: int, is_archived: bool) -> list[GoalModel]:
        async with self.databaseFactory.unit_of_work() as uow:
            return await uow.goals.list_by_user(id_user, is_archived)

    async def get_goal(self, id_user: int, id_goal: int) -> GoalModel | None:
        async with self.databaseFactory.unit_of_work() as uow:
            return await uow.goals.get_for_user(id_goal, id_user)

    async def create_goal(self, id_user: int, name: str) -> GoalOperationResult:
        async with self.databaseFactory.unit_of_work() as uow:
            if await self.__has_active_name(uow, id_user, name):
                return GoalOperationResult.DUPLICATE_NAME

            goal = await uow.goals.add(GoalModel(id_user=id_user, name=name))

        self.info(f'user {id_user} created goal {goal.id}')
        return GoalOperationResult.SUCCESS

    async def rename_goal(self, id_user: int, id_goal: int, name: str) -> GoalOperationResult:
        async with self.databaseFactory.unit_of_work() as uow:
            goal = await uow.goals.get_for_user(id_goal, id_user)
            if goal is None:
                return GoalOperationResult.NOT_FOUND

            if not goal.is_archived and await self.__has_active_name(uow, id_user, name, goal.id):
                return GoalOperationResult.DUPLICATE_NAME

            goal.name = name

        return GoalOperationResult.SUCCESS

    async def set_archived(self, id_user: int, id_goal: int, is_archived: bool) -> GoalOperationResult:
        """Archives or restores the goal. A restored goal must not repeat the name of an active one."""
        async with self.databaseFactory.unit_of_work() as uow:
            goal = await uow.goals.get_for_user(id_goal, id_user)
            if goal is None:
                return GoalOperationResult.NOT_FOUND

            # A button of an old message: the goal is already in this state.
            if goal.is_archived == is_archived:
                return GoalOperationResult.SUCCESS

            if not is_archived and await self.__has_active_name(uow, id_user, goal.name):
                return GoalOperationResult.DUPLICATE_NAME

            goal.is_archived = is_archived

        self.info(f'user {id_user} set goal {id_goal} archived={is_archived}')
        return GoalOperationResult.SUCCESS

    @staticmethod
    async def __has_active_name(uow: IUnitOfWork, id_user: int, name: str, id_goal_exclude: int | None = None) -> bool:
        # Compared in Python: lower() of SQLite does not change Cyrillic letters.
        key = name.casefold()
        goals = await uow.goals.list_by_user(id_user, is_archived=False)
        return any(goal.name.casefold() == key and goal.id != id_goal_exclude for goal in goals)
