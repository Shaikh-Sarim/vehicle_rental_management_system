from fastapi import HTTPException, status

from app.core.security import hash_password
from app.models.employee import Employee
from app.models.enums import EmploymentStatus, UserRole
from app.models.user import User
from app.repositories.employee_repository import EmployeeRepository
from app.repositories.user_repository import UserRepository


class EmployeeService:
    def __init__(self, employees: EmployeeRepository, users: UserRepository):
        self.employees = employees
        self.users = users

    def create(self, payload) -> Employee:
        email = payload.email.strip().lower()
        employee_code = payload.employee_code.strip().upper()

        if self.users.get_by_email(email) is not None:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already exists.")
        if self.employees.get_by_code(employee_code) is not None:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Employee code already exists.")

        user = User(
            full_name=payload.full_name.strip(),
            email=email,
            password_hash=hash_password(payload.password),
            role=UserRole.STAFF,
        )
        self.users.add(user)
        employee = Employee(
            user_id=user.id,
            employee_code=employee_code,
            department=payload.department.strip(),
            phone=payload.phone.strip(),
            employment_status=EmploymentStatus.ACTIVE,
        )
        return self.employees.add(employee)

    def list(self) -> list[Employee]:
        return self.employees.list()

    def get(self, employee_id: int) -> Employee:
        employee = self.employees.get_by_id(employee_id)
        if employee is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found.")
        return employee

    def update(self, employee_id: int, payload) -> Employee:
        employee = self.get(employee_id)
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(employee, field, value)
        return self.employees.update(employee)
