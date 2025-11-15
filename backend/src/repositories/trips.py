from collections.abc import Sequence
from typing import Annotated

from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.core.db.dependencies import SessionDep
from src.models import Task, TaskTemplate, User
from src.models.trips import Trip
from src.repositories.base import BaseRepository
from src.repositories.users import UserRepository, get_user_repository
from src.schemas.trips import TripUpdate


class TripRepository(BaseRepository[Trip]):
    model = Trip

    def __init__(self, session: AsyncSession, user_repository: UserRepository) -> None:
        super().__init__(session)
        self.user_repository = user_repository

    async def get_by_owner(self, owner: User) -> Sequence[Trip]:
        stmt = select(Trip).where(Trip.owner_id == owner.id)
        result = await self.session.scalars(stmt)
        return result.all()

    async def get_by_member(self, member: User) -> Sequence[Trip]:
        stmt = select(Trip).where(Trip.members.any(id=member.id))
        result = await self.session.scalars(stmt)
        return result.all()

    async def create_by_owner_id(self, data: dict, owner_id: int) -> Trip:
        member_ids = data.pop("members_ids") or []
        member_ids.append(owner_id)
        members = await self.user_repository.get_by_ids(member_ids)

        data["owner_id"] = owner_id

        instance = self.model(**data)
        instance.members.extend(members)

        self.session.add(instance)
        await self.session.commit()
        await self.session.refresh(instance)
        return instance

    async def update_with_members(self, instance: Trip, data: TripUpdate) -> Trip:
        update_dict = data.model_dump(exclude_unset=True, exclude={"members_ids"})

        for key, value in update_dict.items():
            setattr(instance, key, value)

        if data.members_ids is not None:
            members = await self.user_repository.get_by_ids(data.members_ids)
            instance.members = members

        await self.session.commit()
        await self.session.refresh(instance)
        return instance

    async def update_tasks(self, instance: Trip, tasks: list[Task]) -> Trip:
        instance.tasks = tasks
        self.session.add(instance)
        await self.session.commit()
        await self.session.refresh(instance)
        return instance


class TaskTemplateRepository(BaseRepository[TaskTemplate]):
    model = TaskTemplate

    async def all(self) -> Sequence[TaskTemplate]:
        stmt = select(self.model).options(selectinload(TaskTemplate.categories))
        result = await self.session.scalars(stmt)
        return result.all()


async def get_task_template_repository(
    session: SessionDep,
) -> TaskTemplateRepository:
    return TaskTemplateRepository(session)


async def get_trip_repository(
    session: SessionDep,
    user_repository: Annotated[UserRepository, Depends(get_user_repository)],
) -> TripRepository:
    return TripRepository(session, user_repository)
