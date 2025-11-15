from collections.abc import Sequence

from sqlalchemy import select

from src.models import TaskCategory
from src.repositories.base import BaseRepository


class TaskCategoryRepository(BaseRepository):
    model = TaskCategory

    async def get_all(self) -> Sequence[TaskCategory]:
        query = select(self.model)
        return (await self.session.scalars(query)).all()
