"""add task priority and progress notes

Revision ID: 3d6f2a1c9e44
Revises: ab71a43dc240
Create Date: 2026-12-14 19:00:00.000000
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = "3d6f2a1c9e44"
down_revision: Union[str, Sequence[str], None] = "ab71a43dc240"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    task_priority = postgresql.ENUM(
        "LOW",
        "MEDIUM",
        "HIGH",
        name="task_priority",
        create_type=False,
    )
    task_priority.create(op.get_bind(), checkfirst=True)
    op.add_column(
        "staff_tasks",
        sa.Column("priority", task_priority, nullable=False, server_default="MEDIUM"),
    )
    op.add_column("staff_tasks", sa.Column("progress_notes", sa.Text(), nullable=True))
    op.alter_column("staff_tasks", "priority", server_default=None)


def downgrade() -> None:
    op.drop_column("staff_tasks", "progress_notes")
    op.drop_column("staff_tasks", "priority")
    task_priority = postgresql.ENUM(
        "LOW",
        "MEDIUM",
        "HIGH",
        name="task_priority",
        create_type=False,
    )
    task_priority.drop(op.get_bind(), checkfirst=True)
