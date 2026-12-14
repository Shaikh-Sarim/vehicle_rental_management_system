from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import date


@dataclass
class BookingContext:
    customer_active: bool = True
    license_valid: bool = True
    start_date: date | None = None
    return_date: date | None = None
    vehicle_available: bool = True
    maintenance_conflict: bool = False
    payment_valid: bool = True
    errors: list[str] = field(default_factory=list)


@dataclass
class ValidationResult:
    valid: bool
    error: str | None = None


class BookingHandler(ABC):
    def __init__(self):
        self._next: BookingHandler | None = None

    def set_next(self, handler: "BookingHandler") -> "BookingHandler":
        self._next = handler
        return handler

    def handle(self, context: BookingContext) -> ValidationResult:
        result = self.validate(context)
        if not result.valid:
            context.errors.append(result.error or "Booking validation failed")
            return result
        if self._next is not None:
            return self._next.handle(context)
        return ValidationResult(True)

    @abstractmethod
    def validate(self, context: BookingContext) -> ValidationResult:
        pass


class CustomerEligibilityHandler(BookingHandler):
    def validate(self, context: BookingContext) -> ValidationResult:
        if not context.customer_active:
            return ValidationResult(False, "Customer account is inactive")
        if not context.license_valid:
            return ValidationResult(False, "Customer driving license is invalid or expired")
        return ValidationResult(True)


class RentalDateValidationHandler(BookingHandler):
    def validate(self, context: BookingContext) -> ValidationResult:
        if context.start_date is None or context.return_date is None:
            return ValidationResult(False, "Both rental dates are required")
        if context.return_date < context.start_date:
            return ValidationResult(False, "Return date cannot precede pickup date")
        return ValidationResult(True)


class VehicleAvailabilityHandler(BookingHandler):
    def validate(self, context: BookingContext) -> ValidationResult:
        if not context.vehicle_available:
            return ValidationResult(False, "Vehicle is not available")
        return ValidationResult(True)


class MaintenanceConflictHandler(BookingHandler):
    def validate(self, context: BookingContext) -> ValidationResult:
        if context.maintenance_conflict:
            return ValidationResult(False, "Vehicle has a conflicting maintenance period")
        return ValidationResult(True)


class PaymentVerificationHandler(BookingHandler):
    def validate(self, context: BookingContext) -> ValidationResult:
        if not context.payment_valid:
            return ValidationResult(False, "Payment verification failed")
        return ValidationResult(True)


def build_booking_validation_chain() -> BookingHandler:
    first = CustomerEligibilityHandler()
    date_handler = RentalDateValidationHandler()
    vehicle_handler = VehicleAvailabilityHandler()
    maintenance_handler = MaintenanceConflictHandler()
    payment_handler = PaymentVerificationHandler()

    first.set_next(date_handler)
    date_handler.set_next(vehicle_handler)
    vehicle_handler.set_next(maintenance_handler)
    maintenance_handler.set_next(payment_handler)
    return first
