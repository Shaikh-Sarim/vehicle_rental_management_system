from datetime import date

from pydantic import BaseModel, Field

from app.models.enums import TaskPriority, TaskStatus


class StaffTaskCreate(BaseModel):
    assigned_to_id: int = Field(gt=0)
    title: str = Field(min_length=3, max_length=150)
    description: str = Field(min_length=3, max_length=2000)
    due_date: date
    priority: TaskPriority = TaskPriority.MEDIUM


class StaffTaskUpdate(BaseModel):
    task_status: TaskStatus | None = None
    progress_notes: str | None = Field(default=None, max_length=4000)


class StaffTaskResponse(StaffTaskCreate):
    id: int
    assigned_by_id: int
    task_status: TaskStatus
    progress_notes: str | None = None

    model_config = {"from_attributes": True}
