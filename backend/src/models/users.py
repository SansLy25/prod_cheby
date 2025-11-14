
from sqlalchemy.orm import Mapped, mapped_column, relationship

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

    owned_trips: Mapped[list["Trip"]] = relationship(
        back_populates="owner", lazy="selectin", cascade="all, delete-orphan"
    )
    membered_trips: Mapped[list["Trip"]] = relationship(
        secondary=trip_members, back_populates="members", lazy="selectin"
    )
    responsible_for_tasks: Mapped[list["Task"]] = relationship(
        secondary="task_responsible", back_populates="responsible_users", lazy="selectin"
    )
    task_association: Mapped[list["TaskResponsible"]] = relationship(
        back_populates="user", lazy="selectin", cascade="all, delete-orphan"
    )
