from collections.abc import Sequence
from typing import Annotated

from fastapi import Depends

from src.core.db.dependencies import SessionDep
from src.core.error import NotFoundError
from src.enums.tasks import TaskStatusEnum
from src.models import Task, TaskCategory, User
from src.repositories.tasks import TaskCategoryRepository, TaskRepository, get_task_repository
from src.schemas.tasks import TaskCreateSchema, TaskUpdateSchema
from src.services.base import BaseService


class TaskService:
    def __init__(self, task_repository: TaskRepository) -> None:
        self.task_repository = task_repository

    async def get_task(self, task_id: int) -> Task:
        """
        Получаем задачу по ID
        """
        task = await self.task_repository.get(task_id)
        if not task:
            raise NotFoundError
        return task

    async def get_tasks_for_user(self, user: User, page, size, status, categories_ids) -> list[Task]:
        """
        Получение всех задач, за которые отвечает пользователь или которые общие
        """
        return await self.task_repository.get_tasks_for_user(user, page, size, status, categories_ids)

    async def get_tasks_for_trip(
        self,
        trip_id: int,
        page: int,
        size: int,
        status: TaskStatusEnum | None,
        categories_ids: list[int] | None,
    ) -> list[Task]:
        """
        Получение всех задач конкретной поездки.

        Пользователь может получить только будучи членом поездки.
        """
        return await self.task_repository.get_tasks_for_trip(
            trip_id, page, size, status, categories_ids
        )

    async def create_task_for_trip(self, trip_id: int, task_data: TaskCreateSchema) -> Task:
        """
        Создание новой задачи для поездки
        """
        return await self.task_repository.create_task_for_trip(trip_id, task_data)

    async def update_task_in_trip(self, task_id: int, update_data: TaskUpdateSchema) -> Task:
        """
        Обновление задачи внутри поездки
        """
        task = await self.task_repository.get(task_id)
        if not task:
            raise NotFoundError

        return await self.task_repository.update_task_for_trip(task, update_data)

    async def delete_task_in_trip(self, task_id: int) -> None:
        """
        Удаление задачи внутри поездки, зависимость гарантирует права пользователя на это.
        """
        task = await self.task_repository.get(task_id)
        if not task:
            raise NotFoundError

        await self.task_repository.delete(task)


async def get_task_service(
    task_repository: Annotated[TaskRepository, Depends(get_task_repository)],
) -> TaskService:
    return TaskService(task_repository)


class TaskCategoryService(BaseService[TaskCategoryRepository]):
    async def get_categories(self) -> Sequence[TaskCategory]:
        return await self.repository.all()


def get_task_category_service(
    session: SessionDep,
) -> TaskCategoryService:
    repository = TaskCategoryRepository(session)
    return TaskCategoryService(repository)
