from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import List

from src.models.base import Base
from src.models.trips import trip_members


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    first_name: Mapped[str]
    second_name: Mapped[str]
    email: Mapped[str] = mapped_column(unique=True)
    fsm_token: Mapped[str | None]
    password_hash: Mapped[str]
    avatar_file_key: Mapped[str | None]

    owned_trips: Mapped[List["Trip"]] = relationship(
        back_populates="owner", lazy="selectin", cascade="all, delete-orphan"
    )
    membered_trips: Mapped[List["Trip"]] = relationship(
        secondary=trip_members, back_populates="members", lazy="selectin"
    )
    responsible_for_tasks: Mapped[List["Task"]] = relationship(
        secondary="task_responsible", back_populates="responsible_users", lazy="selectin"
    )
    task_association: Mapped[List["TaskResponsible"]] = relationship(
        back_populates="user", lazy="selectin", cascade="all, delete-orphan"
    )
