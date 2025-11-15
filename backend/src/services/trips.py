from typing import Annotated

from fastapi import Depends

from src.core.error import NotFoundError, AccessError
from src.models.trips import Trip
from src.repositories.trips import TripRepository, get_trip_repository
from src.repositories.users import UserRepository, get_user_repository
from src.schemas.trips import TripCreate, TripUpdate


class TripService:
    def __init__(self, trip_repository: TripRepository, user_repository: UserRepository):
        self.trip_repository = trip_repository
        self.user_repository = user_repository

    async def create_trip(self, trip_data: TripCreate, owner_id: int) -> Trip:
        trip_dict = trip_data.model_dump()
        member_ids = trip_dict.pop("members_ids", [])
        trip_dict["owner_id"] = owner_id
        
        trip = await self.trip_repository.create(trip_dict)

        if member_ids:
            members = await self.user_repository.get_by_ids(member_ids)
            trip.members.extend(members)
            await self.trip_repository.session.commit()
            await self.trip_repository.session.refresh(trip)

        return trip

    async def get_trip(self, trip_id: int) -> Trip:
        trip = await self.trip_repository.get(trip_id)
        if not trip:
            raise NotFoundError("Путешествие не найдено")
        return trip

    async def update_trip(self, trip_id: int, trip_data: TripUpdate, user_id: int) -> Trip:
        trip = await self.get_trip(trip_id)
        if trip.owner_id != user_id:
            raise AccessError("Вы не владелец этого путешествия")

        trip_dict = trip_data.model_dump(exclude_unset=True)
        member_ids = trip_dict.pop("members_ids", None)

        if member_ids is not None:
            members = await self.user_repository.get_by_ids(member_ids)
            trip.members = members

        return await self.trip_repository.update(trip, trip_dict)

    async def delete_trip(self, trip_id: int, user_id: int) -> None:
        trip = await self.get_trip(trip_id)
        if trip.owner_id != user_id:
            raise AccessError("Вы не владелец этого путешествия")
        await self.trip_repository.delete(trip)


def get_trip_service(
    trip_repository: Annotated[TripRepository, Depends(get_trip_repository)],
    user_repository: Annotated[UserRepository, Depends(get_user_repository)],
) -> TripService:
    return TripService(trip_repository, user_repository)
