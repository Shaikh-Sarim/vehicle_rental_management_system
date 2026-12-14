from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field

from app.models.enums import MaintenanceStatus


class MaintenanceCreate(BaseModel):
    vehicle_id: int = Field(gt=0)
    description: str = Field(min_length=5, max_length=2000)
    maintenance_date: date
    expected_completion_date: date
    cost: Decimal = Field(default=Decimal("0.00"), ge=0, decimal_places=2)


class MaintenanceUpdate(BaseModel):
    description: str | None = Field(default=None, min_length=5, max_length=2000)
    maintenance_date: date | None = None
    expected_completion_date: date | None = None
    actual_completion_date: date | None = None
    cost: Decimal | None = Field(default=None, ge=0, decimal_places=2)
    maintenance_status: MaintenanceStatus | None = None


class MaintenanceResponse(BaseModel):
    id: int
    vehicle_id: int
    description: str
    maintenance_date: date
    expected_completion_date: date
    actual_completion_date: date | None
    cost: Decimal
    maintenance_status: MaintenanceStatus

    model_config = {"from_attributes": True}
