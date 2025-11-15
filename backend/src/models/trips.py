from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, Table, Text, func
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
    description: Mapped[str | None] = mapped_column(Text)
    purpose: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    transport: Mapped[TravelTypeEnum]
    with_kids: Mapped[bool]
    with_pets: Mapped[bool]
    kids_ages: Mapped[list[int]] = mapped_column(ARRAY(Integer))

    owner: Mapped["User"] = relationship(back_populates="owned_trips", lazy="selectin")
    members: Mapped[list["User"]] = relationship(
        secondary=trip_members, back_populates="membered_trips", lazy="selectin"
    )
    tasks: Mapped[list["Task"]] = relationship(
        back_populates="trip",
        lazy="selectin",
        cascade="all, delete-orphan",
        order_by="Task.due_time.desc()"
    )
