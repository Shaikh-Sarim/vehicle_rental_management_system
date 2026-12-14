from datetime import date, datetime

from sqlalchemy import Date, DateTime, ForeignKey, Numeric, Text
from sqlalchemy.dialects.postgresql import ENUM
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.enums import MaintenanceStatus


class Maintenance(Base):
    __tablename__ = "maintenance"

    id: Mapped[int] = mapped_column(primary_key=True)
    vehicle_id: Mapped[int] = mapped_column(ForeignKey("vehicles.id", ondelete="RESTRICT"), nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    maintenance_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    expected_completion_date: Mapped[date] = mapped_column(Date, nullable=False)
    actual_completion_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    cost: Mapped[float] = mapped_column(Numeric(12, 2), default=0, nullable=False)
    maintenance_status: Mapped[MaintenanceStatus] = mapped_column(
        ENUM(MaintenanceStatus, name="maintenance_status", create_constraint=True, validate_strings=True),
        default=MaintenanceStatus.SCHEDULED,
        nullable=False,
        index=True,
    )

    vehicle: Mapped["Vehicle"] = relationship(back_populates="maintenance_records")
