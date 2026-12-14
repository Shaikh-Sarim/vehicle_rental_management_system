from datetime import date
from decimal import Decimal

from pydantic import BaseModel


class VehicleReturnRequest(BaseModel):
    actual_return_date: date


class VehicleReturnResponse(BaseModel):
    booking_id: int
    actual_return_date: date
    late_days: int
    late_charge: Decimal
    booking_status: str
