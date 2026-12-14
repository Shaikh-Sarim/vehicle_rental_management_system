from datetime import date

import pytest
from fastapi import HTTPException

from app.database.session import SessionLocal
from app.models.booking import Booking
from app.models.customer import Customer
from app.models.enums import BookingStatus, DurationType, VehicleStatus
from app.models.rental_plan import RentalPlan
from app.models.user import User
from app.models.vehicle import Vehicle
from app.models.vehicle_category import VehicleCategory
from app.services.return_service import VehicleReturnService


def test_late_return_and_duplicate_return_prevention():
    db = SessionLocal()
    try:
        category = VehicleCategory(name="Return Test Category", description="Test", default_daily_rate=50)
        db.add(category)
        db.flush()

        vehicle = Vehicle(
            category_id=category.id,
            registration_number="RETURN-TEST-1",
            brand="Test",
            model="Return",
            manufacturing_year=2025,
            color="Black",
            transmission="Automatic",
            fuel_type="Petrol",
            seating_capacity=5,
            daily_rate=50,
            vehicle_status=VehicleStatus.AVAILABLE,
        )
        db.add(vehicle)

        user = User(full_name="Return Test User", email="return.test@example.com", password_hash="hash", role="customer")
        db.add(user)
        db.flush()

        customer = Customer(
            user_id=user.id,
            phone="555-9001",
            address="Test Address",
            driving_license_number="RETURN-DL-1",
            license_expiry=date(2030, 1, 1),
        )
        db.add(customer)

        plan = RentalPlan(name="Return Test Daily", duration_type=DurationType.DAILY, duration_value=1, is_active=True)
        db.add(plan)
        db.flush()

        booking = Booking(
            customer_id=customer.id,
            vehicle_id=vehicle.id,
            rental_plan_id=plan.id,
            start_date=date(2026, 1, 1),
            expected_return_date=date(2026, 1, 3),
            booking_status=BookingStatus.CONFIRMED,
            daily_rate_snapshot=50,
            total_amount=150,
        )
        db.add(booking)
        db.commit()

        service = VehicleReturnService(db)
        result = service.process_return(booking.id, date(2026, 1, 4))

        assert result["late_days"] == 1
        assert result["late_charge"] == 50
        assert result["booking_status"] == "completed"

        with pytest.raises(HTTPException) as error:
            service.process_return(booking.id, date(2026, 1, 5))

        assert error.value.status_code == 409
    finally:
        db.rollback()
        booking = db.query(Booking).filter(Booking.daily_rate_snapshot == 50).first()
        if booking:
            db.delete(booking)
        customer = db.query(Customer).filter(Customer.driving_license_number == "RETURN-DL-1").first()
        if customer:
            db.delete(customer)
        user = db.query(User).filter(User.email == "return.test@example.com").first()
        if user:
            db.delete(user)
        db.query(Vehicle).filter(Vehicle.registration_number == "RETURN-TEST-1").delete()
        db.query(VehicleCategory).filter(VehicleCategory.name == "Return Test Category").delete()
        db.query(RentalPlan).filter(RentalPlan.name == "Return Test Daily").delete()
        db.commit()
        db.close()
