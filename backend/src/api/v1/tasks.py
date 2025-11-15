from collections.abc import Sequence
from typing import Annotated

from fastapi import APIRouter, Depends, status, HTTPException

from src.core.error import NotFoundError
from src.dependencies.trips import get_trip_by_permission
from src.dependencies.users import get_current_user
from src.enums.permissions import PermissionEnum
from src.models.tasks import Task, TaskCategory
from src.models.users import User
from src.schemas.tasks import TaskCreateSchema, TaskReadSchema, TaskUpdateSchema, TaskCategorySchema
from src.services.tasks import TaskService, get_task_service, TaskCategoryService, get_task_category_service

router = APIRouter(prefix="/tasks", tags=["Задачи"])


@router.get(
    "/my",
    response_model=list[TaskReadSchema],
    description="Получение всех задач, за которые отвечает пользователь или которые общие.",
    responses={
        200: {"description": "Задачи успешно получены."},
    },
)
async def get_tasks_for_user(
    user: Annotated[User, Depends(get_current_user)],
    task_service: Annotated[TaskService, Depends(get_task_service)],
) -> Sequence[Task]:
    return await task_service.get_tasks_for_user(user)


@router.get(
    "/trip/{trip_id}",
    response_model=list[TaskReadSchema],
    description="Получение всех задач конкретной поездки.",
    responses={
        200: {"description": "Задачи успешно получены."},
        401: {"description": "Пользователь не авторизован."},
        403: {"description": "Нет прав на просмотр задач этой поездки."},
    },
    dependencies=[Depends(get_trip_by_permission(PermissionEnum.READ))],
)
async def get_tasks_for_trip(
    trip_id: int,
    task_service: Annotated[TaskService, Depends(get_task_service)],
) -> list[Task]:
    return await task_service.get_tasks_for_trip(trip_id)


@router.post(
    "/trip/{trip_id}",
    response_model=TaskReadSchema,
    description="Создание задачи для конкретной поездки.",
    responses={
        201: {"description": "Задача успешно создана."},
        401: {"description": "Пользователь не авторизован."},
        403: {"description": "Нет прав на изменение этой поездки."},
    },
    dependencies=[Depends(get_trip_by_permission(PermissionEnum.UPDATE))],
)
async def create_task_for_trip(
    trip_id: int,
    task_data: TaskCreateSchema,
    user: Annotated[User, Depends(get_current_user)],
    task_service: Annotated[TaskService, Depends(get_task_service)],
) -> TaskReadSchema:
    # Превращаем Pydantic объект в словарь
    task_dict = task_data.model_dump()
    task_dict["trip_id"] = trip_id

    # Вызываем сервис, передавая словарь вместо объекта
    created_task = await task_service.create_task_for_trip(
        trip_id=trip_id,
        task_data=task_dict,  # <-- передаем словарь
        responsible_user_ids=None,
    )

    return created_task


@router.patch(
    "/trip/{trip_id}/{task_id}",
    response_model=TaskReadSchema,
    description="Обновление задачи внутри конкретной поездки, проверка прав.",
    responses={
        200: {"description": "Задача успешно обновлена."},
        404: {"description": "Задача не найдена."},
    },
    dependencies=[Depends(get_trip_by_permission(PermissionEnum.UPDATE))],
)
async def update_task_in_trip(
    task_id: int,
    task_service: Annotated[TaskService, Depends(get_task_service)],
) -> Task:
    pass


@router.get(
    "/trip/{trip_id}/{task_id}",
    response_model=TaskReadSchema,
    description="Получение задачи для конкретного путешествия, проверка прав.",
    responses={
        200: {"description": "Задача успешно обновлена."},
        401: {"description": "Пользователь не авторизован."},
        403: {"description": "Нет прав на изменение задачи."},
        404: {"description": "Задача не найдена."},
    },
    dependencies=[Depends(get_trip_by_permission(PermissionEnum.UPDATE))],
)
async def update_task_in_trip(
    task_id: int,
    task_service: Annotated[TaskService, Depends(get_task_service)],
) -> Task:
    try:
        return await task_service.get_task(task_id)
    except NotFoundError:
        raise HTTPException(status_code=404, detail="Задача не найдена.")

@router.delete(
    "/trip/{trip_id}/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    description="Удаление задачи внутри конкретной поездки, проверка прав",
    responses={
        204: {"description": "Задача успешно удалена."},
        401: {"description": "Пользователь не авторизован."},
        403: {"description": "Нет прав на удаление задачи."},
        404: {"description": "Задача не найдена."},
    },
    dependencies=[Depends(get_trip_by_permission(PermissionEnum.DELETE))],
)
async def delete_task_in_trip(
    trip_id: int,
    task_id: int,
    user: Annotated[User, Depends(get_current_user)],
    task_service: Annotated[TaskService, Depends(get_task_service)],
) -> None:
    await task_service.delete_task_in_trip(trip_id, task_id, user)

@router.get(
    "/categories",
    response_model=list[TaskCategorySchema],
    description="Получение всех категорий",
    responses={200: {"description": "Получены все категории"}},
)
async def get_categories(
    category_service: Annotated[
        TaskCategoryService, Depends(get_task_category_service)
    ],
) -> Sequence[TaskCategory]:
    return await category_service.get_categories()