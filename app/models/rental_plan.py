from sqlalchemy import Boolean, Integer, Numeric, String
from sqlalchemy.dialects.postgresql import ENUM
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.enums import DurationType


class RentalPlan(Base):
    __tablename__ = "rental_plans"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    duration_type: Mapped[DurationType] = mapped_column(
        ENUM(DurationType, name="duration_type", create_constraint=True, validate_strings=True),
        nullable=False,
    )
    duration_value: Mapped[int] = mapped_column(Integer, nullable=False)
    weekly_multiplier: Mapped[float | None] = mapped_column(Numeric(8, 4), nullable=True)
    monthly_multiplier: Mapped[float | None] = mapped_column(Numeric(8, 4), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    bookings: Mapped[list["Booking"]] = relationship(back_populates="rental_plan")
