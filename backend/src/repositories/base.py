from typing import Generic, TypeVar

from pyasn1.type.univ import Sequence
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.db.engine import Base

model_type = TypeVar("model_type", bound=Base)
create_schema_type = TypeVar("create_schema_type", bound=BaseModel)
update_schema_type = TypeVar("update_schema_type", bound=BaseModel)


class BaseRepository(Generic[model_type]):
    model: type[model_type]

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get(self, object_id: int) -> model_type | None:
        return await self.session.get(self.model, object_id)

    async def delete(self, instance: model_type) -> None:
        await self.session.delete(instance)
        await self.session.commit()

    async def update_with_members(self, instance: model_type, data: update_schema_type | dict) -> model_type:
        if isinstance(data, BaseModel):
            data = data.model_dump(exclude_unset=True)

        for key, value in data.items():
            setattr(instance, key, value)

        await self.session.commit()
        await self.session.refresh(instance)
        return instance

    async def create_by_owner_id(self, data: create_schema_type | dict) -> model_type:
        instance = self.model(**data.model_dump()) if isinstance(data, BaseModel) else self.model(**data)

        self.session.add(instance)

        try:
            await self.session.commit()
            await self.session.refresh(instance)
        except Exception:
            await self.session.rollback()
            raise
        else:
            return instance

    async def all(self) -> Sequence[model_type]:
        stmt = select(self.model)
        result = await self.session.scalars(stmt)
        return result.all()