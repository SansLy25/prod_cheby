"""Merge heads

Revision ID: bf9999078799
Revises: 807f17d73136, 4fe9262a4e62
Create Date: 2025-11-14 21:02:33.937496

"""

from collections.abc import Sequence

# revision identifiers, used by Alembic.
revision: str = "bf9999078799"
down_revision: str | None = ("807f17d73136", "4fe9262a4e62")
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
