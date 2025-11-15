from typing import Annotated
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.db.dependencies import SessionDep
from src.models.trips import Trip
from src.repositories.base import BaseRepository


class TripRepository(BaseRepository[Trip]):
    model = Trip


def get_trip_repository(
    session: SessionDep,
) -> TripRepository:
    return TripRepository(session)
