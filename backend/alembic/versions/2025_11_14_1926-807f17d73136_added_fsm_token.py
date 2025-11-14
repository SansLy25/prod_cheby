"""added fsm_token

Revision ID: 807f17d73136
Revises: af2fca262497
Create Date: 2025-11-14 19:26:37.048599

"""

from collections.abc import Sequence

# revision identifiers, used by Alembic.
revision: str = "807f17d73136"
down_revision: str | None = "af2fca262497"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
