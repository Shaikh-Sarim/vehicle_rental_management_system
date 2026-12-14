from decimal import Decimal

from pydantic import BaseModel, Field

from app.models.enums import VehicleStatus


class VehicleCategoryCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    description: str | None = Field(default=None, max_length=2000)
    default_daily_rate: Decimal = Field(gt=0, decimal_places=2)


class VehicleCategoryUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    description: str | None = Field(default=None, max_length=2000)
    default_daily_rate: Decimal | None = Field(default=None, gt=0, decimal_places=2)


class VehicleCategoryResponse(VehicleCategoryCreate):
    id: int
    is_active: bool

    model_config = {"from_attributes": True}


class VehicleCreate(BaseModel):
    category_id: int = Field(gt=0)
    registration_number: str = Field(min_length=3, max_length=30)
    brand: str = Field(min_length=1, max_length=100)
    model: str = Field(min_length=1, max_length=100)
    manufacturing_year: int = Field(ge=1900, le=2100)
    color: str = Field(min_length=1, max_length=50)
    transmission: str = Field(min_length=1, max_length=30)
    fuel_type: str = Field(min_length=1, max_length=30)
    seating_capacity: int = Field(ge=1, le=50)
    daily_rate: Decimal = Field(gt=0, decimal_places=2)
    description: str | None = Field(default=None, max_length=2000)
    vehicle_status: VehicleStatus = VehicleStatus.AVAILABLE
    image_path: str | None = Field(default=None, max_length=255)
    image_paths: list[str] = Field(default_factory=list)


class VehicleUpdate(BaseModel):
    category_id: int | None = Field(default=None, gt=0)
    registration_number: str | None = Field(default=None, min_length=3, max_length=30)
    brand: str | None = Field(default=None, min_length=1, max_length=100)
    model: str | None = Field(default=None, min_length=1, max_length=100)
    manufacturing_year: int | None = Field(default=None, ge=1900, le=2100)
    color: str | None = Field(default=None, min_length=1, max_length=50)
    transmission: str | None = Field(default=None, min_length=1, max_length=30)
    fuel_type: str | None = Field(default=None, min_length=1, max_length=30)
    seating_capacity: int | None = Field(default=None, ge=1, le=50)
    daily_rate: Decimal | None = Field(default=None, gt=0, decimal_places=2)
    description: str | None = Field(default=None, max_length=2000)
    vehicle_status: VehicleStatus | None = None
    image_path: str | None = Field(default=None, max_length=255)
    image_paths: list[str] | None = None


class VehicleResponse(VehicleCreate):
    id: int
    is_active: bool

    model_config = {"from_attributes": True}
