from datetime import date, datetime

from sqlalchemy import Date, DateTime, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import ENUM
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base
from app.models.enums import TaskPriority, TaskStatus


class StaffTask(Base):
    __tablename__ = "staff_tasks"

    id: Mapped[int] = mapped_column(primary_key=True)
    assigned_by_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"), nullable=False, index=True)
    assigned_to_id: Mapped[int] = mapped_column(ForeignKey("employees.id", ondelete="RESTRICT"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    due_date: Mapped[date] = mapped_column(Date, nullable=False)
    priority: Mapped[TaskPriority] = mapped_column(
        ENUM(TaskPriority, name="task_priority", create_constraint=True, validate_strings=True),
        default=TaskPriority.MEDIUM,
        nullable=False,
    )
    progress_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    task_status: Mapped[TaskStatus] = mapped_column(
        ENUM(TaskStatus, name="task_status", create_constraint=True, validate_strings=True),
        default=TaskStatus.ASSIGNED,
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
