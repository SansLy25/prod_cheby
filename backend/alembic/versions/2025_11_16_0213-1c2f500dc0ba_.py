"""empty message

Revision ID: 1c2f500dc0ba
Revises: 965bf8e237e5, a8ad58bee821
Create Date: 2025-11-16 02:13:52.822279

"""

from collections.abc import Sequence

# revision identifiers, used by Alembic.
revision: str = "1c2f500dc0ba"
down_revision: str | None = ("965bf8e237e5", "a8ad58bee821")
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
