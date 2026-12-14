from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import require_roles
from app.database.session import get_db
from app.models.enums import UserRole
from app.models.employee import Employee
from app.models.user import User
from app.repositories.employee_repository import EmployeeRepository
from app.repositories.user_repository import UserRepository
from app.schemas.employee import EmployeeCreate, EmployeeResponse, EmployeeUpdate
from app.services.employee_service import EmployeeService


router = APIRouter(tags=["Employees"], dependencies=[Depends(require_roles(UserRole.ADMIN))])


def get_employee_service(db: Session = Depends(get_db)) -> EmployeeService:
    return EmployeeService(EmployeeRepository(db), UserRepository(db))


@router.post("/employees", response_model=EmployeeResponse)
def create_employee(payload: EmployeeCreate, service: EmployeeService = Depends(get_employee_service)):
    return service.create(payload)


@router.get("/employees", response_model=list[EmployeeResponse])
def list_employees(db: Session = Depends(get_db)):
    statement = select(Employee).join(User, Employee.user_id == User.id).where(
        User.role == UserRole.STAFF,
        User.is_active.is_(True),
    ).order_by(Employee.id)
    return list(db.scalars(statement))


@router.get("/employees/{employee_id}", response_model=EmployeeResponse)
def get_employee(employee_id: int, service: EmployeeService = Depends(get_employee_service)):
    return service.get(employee_id)


@router.patch("/employees/{employee_id}", response_model=EmployeeResponse)
def update_employee(employee_id: int, payload: EmployeeUpdate, service: EmployeeService = Depends(get_employee_service)):
    return service.update(employee_id, payload)
