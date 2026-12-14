from sqlalchemy import func, select

from app.models.booking import Booking
from app.models.customer import Customer
from app.models.employee import Employee
from app.models.enums import BookingStatus, EmploymentStatus, MaintenanceStatus, PaymentStatus, UserRole, VehicleStatus
from app.models.maintenance import Maintenance
from app.models.payment import Payment
from app.models.user import User
from app.models.vehicle import Vehicle


class ReportService:
    def __init__(self, db):
        self.db = db

    def dashboard(self) -> dict:
        def count(model, *filters):
            statement = select(func.count()).select_from(model)
            for item in filters:
                statement = statement.where(item)
            return self.db.scalar(statement) or 0

        revenue = self.db.scalar(
            select(func.coalesce(func.sum(Payment.amount), 0)).where(
                Payment.payment_status == PaymentStatus.SUCCESSFUL
            )
        )
        total_customers = self.db.scalar(
            select(func.count(Customer.id))
            .join(User, Customer.user_id == User.id)
            .where(User.role == UserRole.CUSTOMER)
        ) or 0
        total_employees = self.db.scalar(
            select(func.count(Employee.id))
            .join(User, Employee.user_id == User.id)
            .where(
                User.role == UserRole.STAFF,
                User.is_active.is_(True),
                Employee.employment_status == EmploymentStatus.ACTIVE,
            )
        ) or 0

        recent = list(
            self.db.scalars(
                select(Booking).order_by(Booking.created_at.desc()).limit(8)
            )
        )

        return {
            "total_vehicles": count(Vehicle),
            "available_vehicles": count(Vehicle, Vehicle.vehicle_status == VehicleStatus.AVAILABLE),
            "rented_vehicles": count(Vehicle, Vehicle.vehicle_status == VehicleStatus.RENTED),
            "maintenance_vehicles": count(Vehicle, Vehicle.vehicle_status == VehicleStatus.UNDER_MAINTENANCE),
            "total_customers": total_customers,
            "total_employees": total_employees,
            "active_users": count(User, User.is_active.is_(True)),
            "active_bookings": count(Booking, Booking.booking_status.in_({BookingStatus.PENDING, BookingStatus.CONFIRMED, BookingStatus.ACTIVE})),
            "pending_bookings": count(Booking, Booking.booking_status == BookingStatus.PENDING),
            "completed_bookings": count(Booking, Booking.booking_status == BookingStatus.COMPLETED),
            "revenue": float(revenue),
            "maintenance_cost": float(self.db.scalar(
                select(func.coalesce(func.sum(Maintenance.cost), 0)).where(
                    Maintenance.maintenance_status != MaintenanceStatus.CANCELLED
                )
            ) or 0),
            "recent_bookings": [
                {
                    "id": booking.id,
                    "customer_id": booking.customer_id,
                    "vehicle_id": booking.vehicle_id,
                    "status": booking.booking_status.value,
                    "total_amount": float(booking.total_amount),
                }
                for booking in recent
            ],
        }

    def booking_status_distribution(self) -> dict:
        rows = self.db.execute(
            select(Booking.booking_status, func.count(Booking.id))
            .group_by(Booking.booking_status)
        ).all()
        return {status.value: count for status, count in rows}
