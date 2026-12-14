"""add vehicle description

Revision ID: 8f1c2d4e5a67
Revises: 3d6f2a1c9e44
Create Date: 2026-12-14 19:20:00.000000
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "8f1c2d4e5a67"
down_revision: Union[str, Sequence[str], None] = "3d6f2a1c9e44"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("vehicles", sa.Column("description", sa.String(length=2000), nullable=True))


def downgrade() -> None:
    op.drop_column("vehicles", "description")
