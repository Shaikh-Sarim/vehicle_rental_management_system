from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field

from app.models.enums import BookingStatus, PaymentMethod


class BookingCreate(BaseModel):
    customer_id: int = Field(gt=0)
    vehicle_id: int = Field(gt=0)
    rental_plan_id: int = Field(gt=0)
    start_date: date
    expected_return_date: date
    payment_method: PaymentMethod


class BookingCancel(BaseModel):
    reason: str | None = Field(default=None, max_length=500)


class BookingResponse(BaseModel):
    id: int
    customer_id: int
    vehicle_id: int
    rental_plan_id: int
    start_date: date
    expected_return_date: date
    actual_return_date: date | None
    booking_status: BookingStatus
    daily_rate_snapshot: Decimal
    total_amount: Decimal

    model_config = {"from_attributes": True}
