from typing import Generic, TypeVar, Any

from sqlalchemy.ext.asyncio import AsyncSession

from Services.DataBase.DatabaseModel import DatabaseModel

TModel = TypeVar('TModel', bound=DatabaseModel)


class RepositoryAbstract(Generic[TModel]):
    """Queries for one model. Works inside the session of a unit of work and never commits:
    commit and rollback belong to UnitOfWork."""

    model: type[TModel]

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get(self, id: Any) -> TModel | None:
        return await self.session.get(self.model, id)

    async def add(self, item: TModel) -> TModel:
        self.session.add(item)
        # Flush to receive generated values (id, defaults) before commit.
        await self.session.flush()
        return item

    async def delete(self, item: TModel):
        await self.session.delete(item)
