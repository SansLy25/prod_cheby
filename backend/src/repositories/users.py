from collections.abc import Sequence

from pydantic import EmailStr
from sqlalchemy import select

from src.core.db.dependencies import SessionDep
from src.models.users import User
from src.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    model = User

    async def get_by_email(self, email: EmailStr) -> User | None:
        stmt = select(self.model).where(self.model.email == email)
        result = await self.session.scalars(stmt)
        return result.first()

    async def get_by_contains_in_email(self, string: str, limit: int) -> Sequence[User]:
        stmt = select(self.model).where(self.model.email.contains(string)).limit(limit)
        result = await self.session.scalars(stmt)
        return result.all()

    async def get_by_ids(self, ids: list[int]) -> Sequence[User]:
        stmt = select(self.model).where(self.model.id.in_(ids))
        result = await self.session.scalars(stmt)
        return result.all()


async def get_user_repository(session: SessionDep) -> UserRepository:
    return UserRepository(session)
