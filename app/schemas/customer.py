from datetime import date

from pydantic import BaseModel, Field


class CustomerCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=150)
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=8, max_length=128)
    phone: str = Field(min_length=7, max_length=30)
    address: str = Field(min_length=5, max_length=2000)
    driving_license_number: str = Field(min_length=3, max_length=50)
    license_expiry: date


class CustomerUpdate(BaseModel):
    phone: str | None = Field(default=None, min_length=7, max_length=30)
    address: str | None = Field(default=None, min_length=5, max_length=2000)
    driving_license_number: str | None = Field(default=None, min_length=3, max_length=50)
    license_expiry: date | None = None


class CustomerResponse(BaseModel):
    id: int
    user_id: int
    phone: str
    address: str
    driving_license_number: str
    license_expiry: date

    model_config = {"from_attributes": True}
