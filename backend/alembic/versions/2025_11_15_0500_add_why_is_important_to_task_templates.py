"""add why_is_important to task_templates

Revision ID: 8f7f7e7d8c3c
Revises: dbb8033b5dfc
Create Date: 2025-11-15 05:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '8f7f7e7d8c3c'
down_revision = 'dbb8033b5dfc'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('task_templates', sa.Column('why_is_important', sa.Text(), nullable=True))


def downgrade():
    op.drop_column('task_templates', 'why_is_important')
