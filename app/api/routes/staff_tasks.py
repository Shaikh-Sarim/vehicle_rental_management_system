from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_roles
from app.database.session import get_db
from app.models.employee import Employee
from app.models.enums import UserRole
from app.models.staff_task import StaffTask
from app.schemas.staff_task import StaffTaskCreate, StaffTaskResponse, StaffTaskUpdate


router = APIRouter(prefix="/tasks", tags=["Staff Tasks"])


@router.get("", response_model=list[StaffTaskResponse], dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.STAFF))])
def list_tasks(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    statement = select(StaffTask).order_by(StaffTask.created_at.desc())
    if current_user.role == UserRole.STAFF:
        if current_user.employee is None:
            return []
        statement = statement.where(StaffTask.assigned_to_id == current_user.employee.id)
    return list(db.scalars(statement))


@router.post("", response_model=StaffTaskResponse, dependencies=[Depends(require_roles(UserRole.ADMIN))])
def create_task(payload: StaffTaskCreate, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    employee = db.get(Employee, payload.assigned_to_id)
    if employee is None:
        raise HTTPException(status_code=404, detail="Employee not found")
    if employee.user.role != UserRole.STAFF:
        raise HTTPException(status_code=400, detail="Tasks can only be assigned to Staff accounts")
    task = StaffTask(
        assigned_by_id=current_user.id,
        assigned_to_id=employee.id,
        title=payload.title,
        description=payload.description,
        due_date=payload.due_date,
        priority=payload.priority,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@router.patch("/{task_id}", response_model=StaffTaskResponse, dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.STAFF))])
def update_task(
    task_id: int,
    payload: StaffTaskUpdate,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    task = db.get(StaffTask, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    if current_user.role == UserRole.STAFF and (
        current_user.employee is None or task.assigned_to_id != current_user.employee.id
    ):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")
    if payload.task_status is not None:
        task.task_status = payload.task_status
    if payload.progress_notes is not None:
        task.progress_notes = payload.progress_notes
    db.commit()
    db.refresh(task)
    return task
