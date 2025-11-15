from collections.abc import Sequence
from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.db.dependencies import SessionDep
from src.core.error import NotFoundError
from src.models.trips import Trip
from src.models.users import User
from src.repositories.base import BaseRepository
from src.repositories.users import UserRepository, get_user_repository
from src.schemas.trips import TripCreate, TripUpdate


class TripRepository(BaseRepository[Trip]):
    model = Trip

    def __init__(self, session: AsyncSession, user_repository: UserRepository):
        super().__init__(session)
        self.user_repository = user_repository


    async def create(self, data: TripCreate, owner_id: int) -> Trip:
        member_ids = data.members_ids or []
        member_ids.append(owner_id)
        members = await self.user_repository.get_by_ids(member_ids)

        trip_dict = data.model_dump(exclude={"members_ids"})
        trip_dict["owner_id"] = owner_id
        
        instance = self.model(**trip_dict)
        instance.members.extend(members)
        
        self.session.add(instance)
        await self.session.commit()
        await self.session.refresh(instance)
        return instance

    async def update(self, instance: Trip, data: TripUpdate) -> Trip:
        update_dict = data.model_dump(exclude_unset=True, exclude={"members_ids"})
        
        for key, value in update_dict.items():
            setattr(instance, key, value)
        
        if data.members_ids is not None:
            members = await self.user_repository.get_by_ids(data.members_ids)
            instance.members = members
            
        await self.session.commit()
        await self.session.refresh(instance)
        return instance


async def get_trip_repository(
    session: SessionDep,
    user_repository: Annotated[UserRepository, Depends(get_user_repository)],
) -> TripRepository:
    return TripRepository(session, user_repository)
