from collections.abc import Sequence
from typing import Annotated

from fastapi import Depends

from src.core.db.dependencies import SessionDep
from src.core.error import AccessError, NotFoundError
from src.models import TaskCategory, User, Task
from src.repositories.tasks import TaskCategoryRepository, TaskRepository, get_task_repository
from src.schemas.tasks import TaskUpdateSchema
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

    async def get_tasks_for_user(self, user: User) -> list[Task]:
        """
        Получение всех задач, за которые отвечает пользователь или которые общие
        """
        return await self.task_repository.get_tasks_for_user(user)

    async def get_tasks_for_trip(self, trip_id: int) -> list[Task]:
        """
        Получение всех задач конкретной поездки.

        Пользователь может получить только будучи членом поездки.
        """
        return await self.task_repository.get_tasks_for_trip(trip_id)

    async def create_task_for_trip(
        self,
        trip_id: int,
        task_data: dict,
        responsible_user_ids: list[int] | None,
    ) -> Task:
        """
        Создание новой задачи для поездки
        """
        return await self.task_repository.create_task_for_trip(trip_id, task_data, responsible_user_ids)

    async def update_task_in_trip(self, trip_id: int, task_id: int, update_data: TaskUpdateSchema, user: User) -> Task:
        """
        Обновление задачи внутри поездки
        """
        task = await self.task_repository.update_task_in_trip(trip_id, task_id, update_data)
        if not task:
            raise NotFoundError

        if user.id not in [u.id for u in task.responsible_users]:
            raise AccessError

        return task

    async def delete_task_in_trip(self, trip_id: int, task_id: int, user: User) -> None:
        """
        Удаление задачи внутри поездки
        """
        task = await self.task_repository.get_task_by_id(task_id)
        if not task or task.trip_id != trip_id:
            raise NotFoundError

        if user.id not in [u.id for u in task.responsible_users]:
            raise AccessError

        await self.task_repository.delete_task_in_trip(trip_id, task_id)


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
