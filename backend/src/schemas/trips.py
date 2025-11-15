from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from src.enums.trips import DestinationTypeEnum, TravelTypeEnum
from src.schemas.users import UserPublicReadSchema


class TripBase(BaseModel):
    start_date: datetime
    end_date: datetime
    destination_type: Optional[DestinationTypeEnum] = None
    city: Optional[str] = None
    country: Optional[str] = None
    description: Optional[str] = None
    purpose: Optional[str] = None
    transport: TravelTypeEnum
    with_kids: bool = False
    with_pets: bool = False
    kids_ages: list[int] = Field(default_factory=list)


class TripCreate(TripBase):
    members_ids: list[int] = Field(default_factory=list)


class TripUpdate(TripBase):
    members_ids: Optional[list[int]] = None


class TripRead(TripBase):
    id: int
    owner_id: int
    created_at: datetime
    members: list[UserPublicReadSchema]

    class Config:
        orm_mode = True
