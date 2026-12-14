from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.payment import Payment


class PaymentRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, payment_id: int) -> Payment | None:
        return self.db.get(Payment, payment_id)

    def list_all(self) -> list[Payment]:
        statement = select(Payment).order_by(Payment.payment_date.desc())
        return list(self.db.scalars(statement))

    def get_for_booking(self, booking_id: int) -> Payment | None:
        statement = select(Payment).where(Payment.booking_id == booking_id).order_by(Payment.id)
        return self.db.scalar(statement)

    def list_for_booking(self, booking_id: int) -> list[Payment]:
        statement = select(Payment).where(Payment.booking_id == booking_id).order_by(Payment.payment_date.desc())
        return list(self.db.scalars(statement))

    def update(self, payment: Payment) -> Payment:
        self.db.commit()
        self.db.refresh(payment)
        return payment
