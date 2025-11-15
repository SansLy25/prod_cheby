from typing import Annotated, Callable, Awaitable

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from src.core.error import AccessError, NotFoundError
from src.dependencies.users import get_current_user
from src.enums.permissions import PermissionEnum
from src.models import Trip
from src.models.users import User
from src.services.trips import TripService, get_trip_service
from src.services.users import UserService, get_user_service


async def get_trip(
    service: Annotated[TripService, Depends(get_trip_service)],
    trip_id: int,
) -> Trip:
    try:
        return await service.get_trip(trip_id)
    except NotFoundError:
        raise HTTPException(status_code=404, detail="Путешествие не найдено") from None


def get_trip_by_permission(permission: PermissionEnum) -> Callable[..., Awaitable[Trip]]:
    async def inner(
        trip: Annotated[Trip, Depends(get_trip)],
        service: Annotated[TripService, Depends(get_trip_service)],
        user: Annotated[User, Depends(get_current_user)],
    ) -> Trip:
        try:
            await service.check_user_permissions_on_trip(user, trip, permission)
            return trip
        except AccessError:
            raise HTTPException(status_code=403, detail="Вы не можете обновлять это путешествие") from None

    return inner
