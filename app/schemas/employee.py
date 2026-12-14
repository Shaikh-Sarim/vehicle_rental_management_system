from pydantic import BaseModel, Field

from app.models.enums import EmploymentStatus


class EmployeeCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=150)
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=8, max_length=128)
    employee_code: str = Field(min_length=2, max_length=30)
    department: str = Field(min_length=2, max_length=100)
    phone: str = Field(min_length=7, max_length=30)


class EmployeeUpdate(BaseModel):
    department: str | None = Field(default=None, min_length=2, max_length=100)
    phone: str | None = Field(default=None, min_length=7, max_length=30)
    employment_status: EmploymentStatus | None = None


class EmployeeUserResponse(BaseModel):
    full_name: str
    email: str

    model_config = {"from_attributes": True}


class EmployeeResponse(BaseModel):
    id: int
    user_id: int
    user: EmployeeUserResponse
    employee_code: str
    department: str
    phone: str
    employment_status: EmploymentStatus

    model_config = {"from_attributes": True}
