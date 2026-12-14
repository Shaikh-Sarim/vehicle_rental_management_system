from datetime import date
from decimal import Decimal

from fastapi import HTTPException, status

from app.models.enums import BookingStatus, VehicleStatus
from app.patterns.command.commands import CommandInvoker, ProcessVehicleReturnCommand
from app.repositories.booking_repository import BookingRepository
from app.repositories.maintenance_repository import MaintenanceRepository
from app.repositories.vehicle_repository import VehicleRepository


class VehicleReturnService:
    def __init__(self, db):
        self.db = db
        self.bookings = BookingRepository(db)
        self.vehicles = VehicleRepository(db)
        self.maintenance = MaintenanceRepository(db)
        self.command_invoker = CommandInvoker()

    def process_return(self, booking_id: int, actual_return_date: date) -> dict:
        booking = self.bookings.get_by_id(booking_id)
        if booking is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
        if booking.actual_return_date is not None:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Vehicle return has already been processed")
        if booking.booking_status not in {BookingStatus.CONFIRMED, BookingStatus.ACTIVE}:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Booking must be confirmed or active before return")
        if actual_return_date < booking.start_date:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Actual return date cannot precede pickup date")

        late_days = max(0, (actual_return_date - booking.expected_return_date).days)
        late_charge = Decimal(str(booking.daily_rate_snapshot)) * late_days

        def receiver():
            booking.actual_return_date = actual_return_date
            booking.late_charge = late_charge.quantize(Decimal("0.01"))
            booking.booking_status = BookingStatus.COMPLETED

            vehicle = self.vehicles.get_by_id(booking.vehicle_id)
            if vehicle is not None:
                maintenance_conflict = self.maintenance.has_vehicle_conflict(
                    vehicle.id,
                    actual_return_date,
                    actual_return_date,
                )
                if maintenance_conflict:
                    vehicle.vehicle_status = VehicleStatus.UNDER_MAINTENANCE
                else:
                    vehicle.vehicle_status = VehicleStatus.AVAILABLE

            self.bookings.update(booking)
            return {
                "booking_id": booking.id,
                "actual_return_date": actual_return_date,
                "late_days": late_days,
                "late_charge": late_charge.quantize(Decimal("0.01")),
                "booking_status": booking.booking_status.value,
            }

        command = ProcessVehicleReturnCommand(receiver, "Vehicle return processed")
        result = self.command_invoker.execute(command, "staff")
        if not result.successful:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=result.message)
        return result.value
