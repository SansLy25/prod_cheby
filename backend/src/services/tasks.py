from collections.abc import Sequence

from src.core.db.dependencies import SessionDep
from src.models import TaskCategory
from src.repositories.tasks import TaskCategoryRepository
from src.services.base import BaseService


class TaskCategoryService(BaseService[TaskCategoryRepository]):
    async def get_categories(self) -> Sequence[TaskCategory]:
        return await self.repository.get_all()


def get_task_category_service(
    session: SessionDep,
) -> TaskCategoryService:
    repository = TaskCategoryRepository(session)
    return TaskCategoryService(repository)
