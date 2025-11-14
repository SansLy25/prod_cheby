from datetime import datetime
from typing import List

from sqlalchemy import ForeignKey, DateTime, func, String, Table, Column, Integer
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.enums.trips import DestinationTypeEnum, TravelTypeEnum
from src.models.base import Base

trip_members = Table(
    "trip_members",
    Base.metadata,
    Column("user_id", Integer, ForeignKey("users.id"), primary_key=True),
    Column("trip_id", Integer, ForeignKey("trips.id"), primary_key=True),
)


class Trip(Base):
    __tablename__ = "trips"

    id: Mapped[int] = mapped_column(primary_key=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    start_date: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    end_date: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    destination_type: Mapped[DestinationTypeEnum | None]
    city: Mapped[str | None]
    country: Mapped[str | None]
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=func.now()
    )
    transport: Mapped[TravelTypeEnum]
    with_kids: Mapped[bool]
    kids_ages: Mapped[list[int]] = mapped_column(ARRAY(String))

    owner: Mapped["User"] = relationship(back_populates="owned_trips", lazy="selectin")
    members: Mapped[List["User"]] = relationship(
        secondary=trip_members, back_populates="membered_trips", lazy="selectin"
    )
    tasks: Mapped[List["Task"]] = relationship(
        back_populates="trip", lazy="selectin", cascade="all, delete-orphan"
    )
