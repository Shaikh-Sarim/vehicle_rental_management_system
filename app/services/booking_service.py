from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from uuid import uuid4

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.booking import Booking
from app.models.enums import BookingStatus, DurationType, PaymentStatus, VehicleStatus
from app.models.payment import Payment
from app.patterns.adapter.payment import (
    BankTransferAdapter,
    CardPaymentAdapter,
    PaymentRequest,
    WalletPaymentAdapter,
)
from app.patterns.bridge.pricing import (
    DailyRental,
    LuxuryCategory,
    MonthlyRental,
    SUVCategory,
    SedanCategory,
    VanCategory,
    WeeklyRental,
)
from app.patterns.chain.booking_chain import BookingContext, build_booking_validation_chain
from app.patterns.command.commands import CommandInvoker, CreateBookingCommand, CancelBookingCommand
from app.repositories.booking_repository import BookingRepository
from app.repositories.customer_repository import CustomerRepository
from app.repositories.rental_plan_repository import RentalPlanRepository
from app.repositories.vehicle_repository import VehicleRepository


def pending_booking_expired(created_at: datetime, now: datetime | None = None) -> bool:
    current_time = now or datetime.now(timezone.utc)
    if created_at.tzinfo is None:
        created_at = created_at.replace(tzinfo=timezone.utc)
    return current_time.astimezone(timezone.utc) - created_at.astimezone(timezone.utc) >= timedelta(minutes=30)


class BookingService:
    def __init__(self, db: Session):
        self.db = db
        self.bookings = BookingRepository(db)
        self.customers = CustomerRepository(db)
        self.vehicles = VehicleRepository(db)
        self.rental_plans = RentalPlanRepository(db)
        self.command_invoker = CommandInvoker()

    def _category_implementor(self, category_name: str, daily_rate: Decimal):
        category_map = {
            "Sedan": SedanCategory,
            "SUV": SUVCategory,
            "Van": VanCategory,
            "Luxury": LuxuryCategory,
        }
        implementor_class = category_map.get(category_name, SedanCategory)
        return implementor_class(daily_rate)

    def _calculate_charge(self, plan, vehicle, start_date: date, return_date: date) -> Decimal:
        daily_rate = Decimal(str(vehicle.daily_rate))
        category = self._category_implementor(vehicle.category.name, daily_rate)

        if plan.duration_type == DurationType.WEEKLY:
            rental = WeeklyRental(category)
        elif plan.duration_type == DurationType.MONTHLY:
            rental = MonthlyRental(category)
        else:
            rental = DailyRental(category)
        return rental.calculate_charge(start_date, return_date).quantize(Decimal("0.01"))

    def _payment_processor(self, payment_method):
        if payment_method.value == "card":
            return CardPaymentAdapter()
        if payment_method.value == "wallet":
            return WalletPaymentAdapter()
        return BankTransferAdapter()

    def create(self, payload) -> Booking:
        customer = self.customers.get_by_id(payload.customer_id)
        vehicle = self.vehicles.get_by_id(payload.vehicle_id)
        plan = self.rental_plans.get_by_id(payload.rental_plan_id)

        if customer is None:
            raise HTTPException(status_code=404, detail="Customer not found")
        if vehicle is None or not vehicle.is_active:
            raise HTTPException(status_code=404, detail="Vehicle not found")
        if plan is None or not plan.is_active:
            raise HTTPException(status_code=404, detail="Rental plan not found")
        if payload.start_date < date.today():
            raise HTTPException(status_code=400, detail="Pickup date cannot be in the past")

        overlap = self.bookings.has_vehicle_conflict(vehicle.id, payload.start_date, payload.expected_return_date)
        maintenance_conflict = self.bookings.has_maintenance_conflict(vehicle.id, payload.start_date, payload.expected_return_date)

        if overlap:
            raise HTTPException(status_code=409, detail="Vehicle is already booked for the selected dates")

        context = BookingContext(
            customer_active=customer.user.is_active,
            license_valid=customer.license_expiry >= payload.start_date,
            start_date=payload.start_date,
            return_date=payload.expected_return_date,
            vehicle_available=vehicle.vehicle_status == VehicleStatus.AVAILABLE,
            maintenance_conflict=maintenance_conflict,
            payment_valid=True,
        )
        result = build_booking_validation_chain().handle(context)
        if not result.valid:
            raise HTTPException(status_code=400, detail=result.error)

        total_amount = self._calculate_charge(plan, vehicle, payload.start_date, payload.expected_return_date)

        def receiver():
            booking = Booking(
                customer_id=customer.id,
                vehicle_id=vehicle.id,
                rental_plan_id=plan.id,
                start_date=payload.start_date,
                expected_return_date=payload.expected_return_date,
                booking_status=BookingStatus.PENDING,
                daily_rate_snapshot=Decimal(str(vehicle.daily_rate)),
                total_amount=total_amount,
            )
            created = self.bookings.add(booking)

            payment = Payment(
                booking_id=created.id,
                amount=total_amount,
                payment_method=payload.payment_method,
                payment_status=PaymentStatus.PENDING,
                transaction_reference=f"PENDING-{created.id}-{uuid4()}",
            )
            self.db.add(payment)
            self.db.commit()
            self.db.refresh(created)
            return created

        command = CreateBookingCommand(receiver, "Booking created")
        command_result = self.command_invoker.execute(command, customer.user.email)
        if not command_result.successful:
            raise HTTPException(status_code=400, detail=command_result.message)
        return command_result.value

    def approve(self, booking_id: int) -> Booking:
        booking = self.get(booking_id)
        if booking.booking_status != BookingStatus.PENDING:
            raise HTTPException(status_code=400, detail="Only pending bookings can be approved")

        conflict = self.bookings.has_vehicle_conflict(
            booking.vehicle_id,
            booking.start_date,
            booking.expected_return_date,
            exclude_booking_id=booking.id,
        )
        if conflict:
            raise HTTPException(status_code=409, detail="Vehicle is already reserved for the selected dates")

        successful_payment = any(
            payment.payment_status == PaymentStatus.SUCCESSFUL
            for payment in booking.payments
        )
        if not successful_payment:
            raise HTTPException(status_code=400, detail="A successful payment is required before approval")

        booking.booking_status = BookingStatus.CONFIRMED
        vehicle = self.vehicles.get_by_id(booking.vehicle_id)
        if vehicle:
            vehicle.vehicle_status = VehicleStatus.RESERVED
        return self.bookings.update(booking)

    def reject(self, booking_id: int) -> Booking:
        booking = self.get(booking_id)
        if booking.booking_status != BookingStatus.PENDING:
            raise HTTPException(status_code=400, detail="Only pending bookings can be rejected")
        booking.booking_status = BookingStatus.REJECTED
        vehicle = self.vehicles.get_by_id(booking.vehicle_id)
        if vehicle is not None:
            vehicle.vehicle_status = VehicleStatus.AVAILABLE
        return self.bookings.update(booking)

    def activate(self, booking_id: int) -> Booking:
        booking = self.get(booking_id)
        if booking.booking_status != BookingStatus.CONFIRMED:
            raise HTTPException(status_code=400, detail="Only confirmed bookings can become active")
        booking.booking_status = BookingStatus.ACTIVE
        vehicle = self.vehicles.get_by_id(booking.vehicle_id)
        if vehicle:
            vehicle.vehicle_status = VehicleStatus.RENTED
        return self.bookings.update(booking)

    def get(self, booking_id: int) -> Booking:
        booking = self.bookings.get_by_id(booking_id)
        if booking is None:
            raise HTTPException(status_code=404, detail="Booking not found")
        if (
            booking.booking_status == BookingStatus.PENDING
            and pending_booking_expired(booking.created_at)
        ):
            booking.booking_status = BookingStatus.CANCELLED
            vehicle = self.vehicles.get_by_id(booking.vehicle_id)
            if vehicle is not None:
                vehicle.vehicle_status = VehicleStatus.AVAILABLE
            self.bookings.update(booking)
        return booking

    def cancel(self, booking_id: int) -> Booking:
        booking = self.get(booking_id)
        if booking.booking_status not in {BookingStatus.PENDING, BookingStatus.CONFIRMED}:
            raise HTTPException(status_code=400, detail="Only pending or confirmed bookings can be cancelled")

        def receiver():
            booking.booking_status = BookingStatus.CANCELLED
            vehicle = self.vehicles.get_by_id(booking.vehicle_id)
            if vehicle is not None:
                vehicle.vehicle_status = VehicleStatus.AVAILABLE
            return self.bookings.update(booking)

        command = CancelBookingCommand(receiver, "Booking cancelled")
        result = self.command_invoker.execute(command, str(booking.customer_id))
        if not result.successful:
            raise HTTPException(status_code=400, detail=result.message)
        return result.value
