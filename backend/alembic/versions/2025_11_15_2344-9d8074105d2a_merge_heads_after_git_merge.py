"""Merge heads after git merge

Revision ID: 9d8074105d2a
Revises: 965bf8e237e5, a8ad58bee821
Create Date: 2025-11-15 23:44:49.930328

"""

from collections.abc import Sequence

# revision identifiers, used by Alembic.
revision: str = "9d8074105d2a"
down_revision: str | None = ("965bf8e237e5", "a8ad58bee821")
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
