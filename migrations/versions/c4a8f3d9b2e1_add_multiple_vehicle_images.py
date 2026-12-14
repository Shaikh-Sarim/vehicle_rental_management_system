"""add multiple vehicle images

Revision ID: c4a8f3d9b2e1
Revises: 8f1c2d4e5a67
Create Date: 2026-12-14 19:35:00.000000
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "c4a8f3d9b2e1"
down_revision: Union[str, Sequence[str], None] = "8f1c2d4e5a67"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "vehicles",
        sa.Column("image_paths", sa.JSON(), nullable=False, server_default=sa.text("'[]'")),
    )
    op.alter_column("vehicles", "image_paths", server_default=None)


def downgrade() -> None:
    op.drop_column("vehicles", "image_paths")
