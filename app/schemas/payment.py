from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel

from app.models.enums import PaymentMethod, PaymentStatus


class PaymentProcess(BaseModel):
    payment_method: PaymentMethod


class PaymentResponse(BaseModel):
    id: int
    booking_id: int
    amount: Decimal
    payment_method: PaymentMethod
    payment_status: PaymentStatus
    transaction_reference: str
    payment_date: datetime

    model_config = {"from_attributes": True}
