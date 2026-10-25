from sqlalchemy import select

from Services.DataBase.Models.GoalModel import GoalModel
from Services.DataBase.Repositories.RepositoryAbstract import RepositoryAbstract


class GoalRepository(RepositoryAbstract[GoalModel]):
    model = GoalModel

    async def list_by_user(self, id_user: int, is_archived: bool) -> list[GoalModel]:
        result = await self.session.execute(
            select(GoalModel)
            .where(GoalModel.id_user == id_user, GoalModel.is_archived == is_archived)
            .order_by(GoalModel.id))
        return list(result.scalars())

    async def get_for_user(self, id_goal: int, id_user: int) -> GoalModel | None:
        """The goal only if it belongs to the user: ids come from callback data and can be forged."""
        result = await self.session.execute(
            select(GoalModel).where(GoalModel.id == id_goal, GoalModel.id_user == id_user))
        return result.scalar_one_or_none()
