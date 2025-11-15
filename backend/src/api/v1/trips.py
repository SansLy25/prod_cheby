from collections.abc import Sequence
from typing import Annotated

from fastapi import APIRouter, Depends, status
from fastapi.params import Query

from src.dependencies.trips import get_trip_by_permission
from src.dependencies.users import get_current_user
from src.enums.permissions import PermissionEnum
from src.models import Trip, TaskCategory
from src.models.users import User
from src.schemas.tasks import TaskCategorySchema
from src.schemas.trips import TripCreate, TripRead, TripUpdate
from src.services.tasks import TaskCategoryService, get_task_category_service
from src.services.trips import TripService, get_trip_service

router = APIRouter(prefix="/trips", tags=["Путешествия"])


@router.post(
    "/",
    response_model=TripRead,
    status_code=status.HTTP_201_CREATED,
    description="Создание нового путешествия.",
    responses={
        200: {"description": "Успешное создание путешествия."},
        401: {"description": "Пользователь не авторизован."},
    },
)
async def create_trip(
    trip_data: TripCreate,
    user: Annotated[User, Depends(get_current_user)],
    trip_service: Annotated[TripService, Depends(get_trip_service)],
) -> Trip:
    return await trip_service.create_trip(trip_data, user)


@router.get(
    "/",
    response_model=list[TripRead],
    status_code=status.HTTP_201_CREATED,
    description="Получение своих путешествий.",
    responses={
        200: {"description": "Успешное получение путешествия."},
        401: {"description": "Пользователь не авторизован."},
    },
)
async def get_trips(
    user: Annotated[User, Depends(get_current_user)],
    trip_service: Annotated[TripService, Depends(get_trip_service)],
    only_owned: bool = Query(default=False),
) -> Sequence[Trip]:
    return await trip_service.get_trips(user, only_owned)


@router.get(
    "/{trip_id}",
    response_model=TripRead,
    description="Получение информации о путешествии по его ID, получить может только член.",
    responses={
        200: {"description": "Успешное получение информации о путешествии."},
        404: {"description": "Путешествие не найдено."},
    },
)
async def get_trip(
    trip: Annotated[Trip, Depends(get_trip_by_permission(PermissionEnum.READ))],
) -> Trip:
    return trip


@router.patch(
    "/{trip_id}",
    response_model=TripRead,
    description="Обновление информации о путешествии, обновить может только член.",
    responses={
        200: {"description": "Успешное обновление информации о путешествии."},
        401: {"description": "Пользователь не авторизован."},
        403: {"description": "Вы не владелец этого путешествия."},
        404: {"description": "Путешествие не найдено."},
    },
)
async def update_trip(
    trip: Annotated[Trip, Depends(get_trip_by_permission(PermissionEnum.UPDATE))],
    trip_service: Annotated[TripService, Depends(get_trip_service)],
    update_data: TripUpdate,
) -> Trip:
    return await trip_service.update_trip(trip, update_data)


@router.delete(
    "/{trip_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    description="Удаление путешествия, удалить может только владелец.",
    responses={
        204: {"description": "Успешное удаление путешествия."},
        401: {"description": "Пользователь не авторизован."},
        403: {"description": "Вы не владелец этого путешествия."},
        404: {"description": "Путешествие не найдено."},
    },
)
async def delete_trip(
    trip: Annotated[Trip, Depends(get_trip_by_permission(PermissionEnum.DELETE))],
    trip_service: Annotated[TripService, Depends(get_trip_service)],
) -> None:
    await trip_service.delete_trip(trip)


@router.get(
    "/tasks/categories",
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
