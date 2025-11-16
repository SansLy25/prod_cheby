from collections.abc import Sequence
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi_cache.decorator import cache

from src.core.error import NotFoundError
from src.dependencies.tasks import TaskFilterParams
from src.dependencies.trips import get_trip_by_permission
from src.dependencies.users import get_current_user
from src.enums.permissions import PermissionEnum
from src.models.tasks import Task, TaskCategory
from src.models.users import User
from src.schemas.tasks import (
    MyTaskReadSchema,
    StatusSchema,
    TaskCategorySchema,
    TaskCreateSchema,
    TaskReadSchema,
    TaskUpdateSchema,
)
from src.services.tasks import TaskCategoryService, TaskService, get_task_category_service, get_task_service

router = APIRouter(prefix="/tasks", tags=["Задачи"])


@router.get(
    "/my",
    description="Получение всех задач, за которые отвечает пользователь или которые общие.",
    responses={
        200: {"description": "Задачи успешно получены."},
    },
)
async def get_tasks_for_user(
    user: Annotated[User, Depends(get_current_user)],
    task_service: Annotated[TaskService, Depends(get_task_service)],
    filters: Annotated[TaskFilterParams, Depends()],
) -> list[MyTaskReadSchema]:
    return await task_service.get_tasks_for_user(
        user, filters.page, filters.size, filters.status, filters.categories_ids
    )


@router.get(
    "/trip/{trip_id}",
    response_model=list[TaskReadSchema],
    description="Получение всех задач конкретной поездки.",
    responses={
        200: {"description": "Задачи успешно получены."},
        403: {"description": "Нет прав на просмотр задач этой поездки."},
        404: {"description": "Поездка не найдена."},
    },
    dependencies=[Depends(get_trip_by_permission(PermissionEnum.READ))],
)
async def get_tasks_for_trip(
    trip_id: int,
    task_service: Annotated[TaskService, Depends(get_task_service)],
    filters: Annotated[TaskFilterParams, Depends()],
) -> Sequence[Task]:
    return await task_service.get_tasks_for_trip(
        trip_id, filters.page, filters.size, filters.status, filters.categories_ids
    )


@router.post(
    "/trip/{trip_id}",
    response_model=TaskReadSchema,
    status_code=status.HTTP_201_CREATED,
    description="Создание задачи для конкретной поездки.",
    responses={
        201: {"description": "Задача успешно создана."},
        403: {"description": "Нет прав на изменение этой поездки."},
        404: {"description": "Поездка не найдена."},
    },
    dependencies=[Depends(get_trip_by_permission(PermissionEnum.UPDATE))],
)
async def create_task_for_trip(
    trip_id: int,
    task_data: TaskCreateSchema,
    task_service: Annotated[TaskService, Depends(get_task_service)],
) -> Task:
    return await task_service.create_task_for_trip(trip_id, task_data)


@router.patch(
    "/trip/{trip_id}/{task_id}",
    response_model=TaskReadSchema,
    description="Обновление задачи внутри конкретной поездки, проверка прав.",
    responses={
        200: {"description": "Задача успешно обновлена."},
        404: {"description": "Задача не найдена."},
        403: {"description": "Нет прав на получение задачи."},
    },
    dependencies=[Depends(get_trip_by_permission(PermissionEnum.UPDATE))],
)
async def update_task_in_trip(
    task_id: int,
    task_data: TaskUpdateSchema,
    task_service: Annotated[TaskService, Depends(get_task_service)],
) -> Task:
    try:
        return await task_service.update_task_in_trip(task_id, task_data)
    except NotFoundError:
        raise HTTPException(status_code=404, detail="Задача не найдена.") from None


@router.post(
    "/trip/{trip_id}/{task_id}/user_status",
    response_model=TaskReadSchema,
    description="Обновление пользовательского статуса задачи, в отличие от"
    " PATCH /trip/{trip_id}/{task_id} обновляет статус для текущего пользователя, а не для всех.",
    responses={
        200: {"description": "Задача успешно обновлена."},
        404: {"description": "Задача не найдена."},
        403: {"description": "Нет прав на получение задачи."},
    },
    dependencies=[Depends(get_trip_by_permission(PermissionEnum.UPDATE))],
)
async def update_user_status_in_task(
    user: Annotated[User, Depends(get_current_user)],
    status_data: StatusSchema,
    task_id: int,
    task_service: Annotated[TaskService, Depends(get_task_service)],
) -> Task:
    try:
        return await task_service.update_user_status_in_task(user, status_data, task_id)
    except NotFoundError:
        raise HTTPException(status_code=404, detail="Задача не найдена.") from None


@router.get(
    "/trip/{trip_id}/{task_id}",
    response_model=TaskReadSchema,
    description="Получение задачи для конкретного путешествия, проверка прав.",
    responses={
        200: {"description": "Задача успешно обновлена."},
        403: {"description": "Нет прав на изменение задачи."},
        404: {"description": "Задача не найдена."},
    },
    dependencies=[Depends(get_trip_by_permission(PermissionEnum.READ))],
)
async def get_task_in_trip(
    task_id: int,
    task_service: Annotated[TaskService, Depends(get_task_service)],
) -> Task:
    try:
        return await task_service.get_task(task_id)
    except NotFoundError:
        raise HTTPException(status_code=404, detail="Задача не найдена.") from None


@router.delete(
    "/trip/{trip_id}/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    description="Удаление задачи внутри конкретной поездки, проверка прав",
    responses={
        204: {"description": "Задача успешно удалена."},
        403: {"description": "Нет прав на удаление задачи."},
        404: {"description": "Задача не найдена."},
    },
    dependencies=[Depends(get_trip_by_permission(PermissionEnum.DELETE))],
)
async def delete_task_in_trip(
    trip_id: int,
    task_service: Annotated[TaskService, Depends(get_task_service)],
) -> None:
    try:
        await task_service.delete_task_in_trip(trip_id)
    except NotFoundError:
        raise HTTPException(status_code=404, detail="Задача не найдена.") from None


@router.get(
    "/categories",
    response_model=list[TaskCategorySchema],
    description="Получение всех категорий",
    responses={200: {"description": "Получены все категории"}},
)
@cache(expire=40)
async def get_categories(
    category_service: Annotated[TaskCategoryService, Depends(get_task_category_service)],
) -> Sequence[TaskCategory]:
    return await category_service.get_categories()
