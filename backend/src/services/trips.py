from collections.abc import Sequence
from typing import Annotated

from fastapi import Depends

from src.core.error import AccessError, NotFoundError
from src.enums.permissions import PermissionEnum
from src.models import User
from src.models.trips import Trip
from src.repositories.trips import TripRepository, get_trip_repository
from src.schemas.trips import TripCreate, TripUpdate


class TripService:
    def __init__(self, trip_repository: TripRepository) -> None:
        self.trip_repository = trip_repository

    async def create_trip(self, trip_data: TripCreate, owner: User) -> Trip:
        """
        Создание нового путешествия
        """
        trip_data_dict = trip_data.model_dump()
        trip_data_dict.pop("auto_generate_tasks")
        return await self.trip_repository.create(trip_data_dict, owner.id)

    async def get_trip(self, trip_id: int) -> Trip:
        """
        Получаем путешествие, тут прокинута зависимость для Permission.READ
        """
        trip = await self.trip_repository.get(trip_id)
        if not trip:
            raise NotFoundError

        return trip

    async def get_trips(self, user: User, only_owned: bool) -> Sequence[Trip]:
        """
        Получение своих путешествий, можно получить как membered так и owned путешествия
        """
        if only_owned:
            return await self.trip_repository.get_by_owner(user)

        return await self.trip_repository.get_by_member(user)

    async def check_user_permissions_on_trip(self, user: User, trip: Trip, permission: PermissionEnum) -> None:
        """
        Проверка прав пользователя на действие, для зависимостей
        """
        match permission:
            case PermissionEnum.UPDATE:
                if user not in trip.members:
                    raise AccessError
            case PermissionEnum.READ:
                if user not in trip.members:
                    raise AccessError
            case PermissionEnum.DELETE:
                if trip.owner_id != user.id:
                    raise AccessError

    async def update_trip(self, trip: Trip, trip_data: TripUpdate) -> Trip:
        """
        Обновляем путешествие, тут прокинута зависимость для Permission.UPDATE
        """
        return await self.trip_repository.update(trip, trip_data)

    async def delete_trip(self, trip: Trip) -> None:
        """
        Удаление путешествия, тут прокинута зависимость для Permission.DELETE
        """
        await self.trip_repository.delete(trip)


async def get_trip_service(
    trip_repository: Annotated[TripRepository, Depends(get_trip_repository)],
) -> TripService:
    return TripService(trip_repository)
