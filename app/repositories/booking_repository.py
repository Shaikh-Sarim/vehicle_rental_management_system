from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.booking import Booking
from app.models.enums import BookingStatus
from app.repositories.maintenance_repository import MaintenanceRepository


class BookingRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, booking_id: int) -> Booking | None:
        return self.db.get(Booking, booking_id)

    def has_vehicle_conflict(self, vehicle_id: int, start_date, return_date, exclude_booking_id: int | None = None) -> bool:
        reserving_statuses = {
            BookingStatus.PENDING,
            BookingStatus.CONFIRMED,
            BookingStatus.ACTIVE,
        }
        statement = select(Booking.id).where(
            Booking.vehicle_id == vehicle_id,
            Booking.booking_status.in_(reserving_statuses),
            Booking.start_date <= return_date,
            Booking.expected_return_date >= start_date,
        )
        if exclude_booking_id is not None:
            statement = statement.where(Booking.id != exclude_booking_id)
        statement = statement.limit(1)
        return self.db.scalar(statement) is not None

    def has_maintenance_conflict(self, vehicle_id: int, start_date, return_date) -> bool:
        return MaintenanceRepository(self.db).has_vehicle_conflict(
            vehicle_id,
            start_date,
            return_date,
        )

    def list_for_customer(self, customer_id: int) -> list[Booking]:
        statement = select(Booking).where(Booking.customer_id == customer_id).order_by(Booking.created_at.desc())
        return list(self.db.scalars(statement))

    def add(self, booking: Booking) -> Booking:
        self.db.add(booking)
        self.db.commit()
        self.db.refresh(booking)
        return booking

    def update(self, booking: Booking) -> Booking:
        self.db.commit()
        self.db.refresh(booking)
        return booking
