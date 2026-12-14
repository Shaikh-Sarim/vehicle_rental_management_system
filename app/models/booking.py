from datetime import date, datetime

from sqlalchemy import Date, DateTime, ForeignKey, Numeric
from sqlalchemy.dialects.postgresql import ENUM
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.enums import BookingStatus


class Booking(Base):
    __tablename__ = "bookings"

    id: Mapped[int] = mapped_column(primary_key=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id", ondelete="RESTRICT"), nullable=False, index=True)
    vehicle_id: Mapped[int] = mapped_column(ForeignKey("vehicles.id", ondelete="RESTRICT"), nullable=False, index=True)
    rental_plan_id: Mapped[int] = mapped_column(ForeignKey("rental_plans.id", ondelete="RESTRICT"), nullable=False, index=True)
    start_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    expected_return_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    actual_return_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    booking_status: Mapped[BookingStatus] = mapped_column(
        ENUM(BookingStatus, name="booking_status", create_constraint=True, validate_strings=True),
        default=BookingStatus.PENDING,
        nullable=False,
        index=True,
    )
    daily_rate_snapshot: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    total_amount: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    late_charge: Mapped[float] = mapped_column(Numeric(12, 2), default=0, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    customer: Mapped["Customer"] = relationship(back_populates="bookings")
    vehicle: Mapped["Vehicle"] = relationship(back_populates="bookings")
    rental_plan: Mapped["RentalPlan"] = relationship(back_populates="bookings")
    payments: Mapped[list["Payment"]] = relationship(back_populates="booking")
    events: Mapped[list["BookingEvent"]] = relationship(back_populates="booking")
