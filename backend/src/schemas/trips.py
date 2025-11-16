from datetime import datetime

from pydantic import BaseModel, Field

from src.enums.trips import DestinationTypeEnum, TravelPurposeEnum, TravelTypeEnum
from src.schemas.tasks import TaskReadSchema
from src.schemas.users import UserPublicReadSchema


class TripBase(BaseModel):
    start_date: datetime
    end_date: datetime
    destination_type: DestinationTypeEnum | None = None
    city: str
    country: str = ""
    description: str | None = None
    purpose: TravelPurposeEnum
    transport: TravelTypeEnum
    with_kids: bool = False
    with_pets: bool = False
    kids_ages: list[int] = Field(default_factory=list)


class TripCreate(TripBase):
    members_ids: list[int] = Field(default_factory=list)
    auto_generate_tasks: bool = True


class TripUpdate(BaseModel):
    start_date: datetime | None = None
    end_date: datetime | None = None
    destination_type: DestinationTypeEnum | None = None
    city: str | None = None
    country: str | None = None
    description: str | None = None
    purpose: TravelPurposeEnum | None = None
    transport: TravelTypeEnum | None = None
    with_kids: bool | None = None
    with_pets: bool | None = None
    kids_ages: list[int] | None = None
    members_ids: list[int] | None = None


class TripRead(TripBase):
    id: int
    owner_id: int
    created_at: datetime
    members: list[UserPublicReadSchema]
    tasks: list[TaskReadSchema]

    class Config:
        orm_mode = True
