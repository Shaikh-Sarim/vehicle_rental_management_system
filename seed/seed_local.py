from sqlalchemy import select

from app.core.config import get_settings
from app.core.security import hash_password
from app.database.session import SessionLocal
from app.models import customer as customer_models
from app.models import employee as employee_models
from app.models import vehicle as vehicle_models
from app.models.customer import Customer
from app.models.employee import Employee
from app.models.enums import EmploymentStatus, UserRole, VehicleStatus
from app.models.user import User
from app.models.vehicle import Vehicle
from app.models.vehicle_category import VehicleCategory
from app.models.rental_plan import RentalPlan
from app.models.enums import DurationType


def get_or_create(db, model, unique_field, unique_value, defaults):
    statement = select(model).where(unique_field == unique_value)
    record = db.scalar(statement)
    if record is None:
        record = model(**defaults)
        db.add(record)
        db.flush()
    return record


def seed():
    seed_password = get_settings().seed_password
    if not seed_password:
        raise RuntimeError("Set SEED_PASSWORD in .env before running the local seed.")

    db = SessionLocal()
    password_hash = hash_password(seed_password)

    try:
        users = {}
        user_specs = [
            ("admin@vrms.local", "Admin User", UserRole.ADMIN),
            ("aisha.staff@vrms.local", "Aisha Staff", UserRole.STAFF),
            ("omar.customer@vrms.local", "Omar Customer", UserRole.CUSTOMER),
            ("sara.customer@vrms.local", "Sara Customer", UserRole.CUSTOMER),
            ("layla.customer@vrms.local", "Layla Customer", UserRole.CUSTOMER),
        ]

        for email, full_name, role in user_specs:
            users[email] = get_or_create(
                db,
                User,
                User.email,
                email,
                {
                    "full_name": full_name,
                    "email": email,
                    "password_hash": password_hash,
                    "role": role,
                    "is_active": True,
                },
            )

        categories = {}
        category_specs = [
            ("Sedan", "Comfortable executive and family sedans.", 65),
            ("SUV", "Mid-size and premium sport utility vehicles.", 95),
            ("Van", "Passenger and commercial vans.", 110),
            ("Luxury", "Premium luxury vehicles.", 180),
            ("Compact", "Efficient compact city vehicles.", 45),
        ]

        for name, description, daily_rate in category_specs:
            categories[name] = get_or_create(
                db,
                VehicleCategory,
                VehicleCategory.name,
                name,
                {
                    "name": name,
                    "description": description,
                    "default_daily_rate": daily_rate,
                    "is_active": True,
                },
            )

        customer_specs = [
            ("omar.customer@vrms.local", "555-3001", "12 Palm Avenue", "DL-OMAR-001", "2031-06-30"),
            ("sara.customer@vrms.local", "555-3002", "24 Cedar Road", "DL-SARA-002", "2032-03-31"),
            ("layla.customer@vrms.local", "555-3003", "38 River Street", "DL-LAYLA-003", "2031-11-30"),
        ]

        from datetime import date

        for email, phone, address, license_number, expiry in customer_specs:
            get_or_create(
                db,
                Customer,
                Customer.driving_license_number,
                license_number,
                {
                    "user_id": users[email].id,
                    "phone": phone,
                    "address": address,
                    "driving_license_number": license_number,
                    "license_expiry": date.fromisoformat(expiry),
                },
            )

        employee_specs = [
            ("aisha.staff@vrms.local", "EMP-001", "Operations", "555-2001"),
        ]

        for email, code, department, phone in employee_specs:
            get_or_create(
                db,
                Employee,
                Employee.employee_code,
                code,
                {
                    "user_id": users[email].id,
                    "employee_code": code,
                    "department": department,
                    "phone": phone,
                    "employment_status": EmploymentStatus.ACTIVE,
                },
            )

        for name, duration_type, duration_value in (
            ("Daily Rental", DurationType.DAILY, 1),
            ("Weekly Rental", DurationType.WEEKLY, 7),
            ("Monthly Rental", DurationType.MONTHLY, 30),
        ):
            get_or_create(
                db,
                RentalPlan,
                RentalPlan.name,
                name,
                {"name": name, "duration_type": duration_type, "duration_value": duration_value, "is_active": True},
            )

        vehicle_specs = [
            ("Sedan", "VRMS-1001", "Toyota", "Camry", 2025, "Graphite", "Automatic", "Petrol", 5, 70),
            ("SUV", "VRMS-1002", "Hyundai", "Santa Fe", 2024, "White", "Automatic", "Hybrid", 7, 105),
            ("Van", "VRMS-1003", "Mercedes-Benz", "Vito", 2024, "Silver", "Automatic", "Diesel", 8, 125),
            ("Luxury", "VRMS-1004", "BMW", "5 Series", 2025, "Black", "Automatic", "Petrol", 5, 195),
            ("Compact", "VRMS-1005", "Honda", "Civic", 2024, "Champagne", "Automatic", "Hybrid", 5, 50),
        ]

        image_paths = {
            "VRMS-1001": "/static/images/toyota-camry.svg",
            "VRMS-1002": "/static/images/hyundai-santa-fe.svg",
            "VRMS-1003": "/static/images/mercedes-vito.svg",
            "VRMS-1004": "/static/images/bmw-5-series.svg",
            "VRMS-1005": "/static/images/honda-civic.svg",
        }

        for category_name, registration, brand, model, year, color, transmission, fuel, seats, rate in vehicle_specs:
            vehicle = get_or_create(
                db,
                Vehicle,
                Vehicle.registration_number,
                registration,
                {
                    "category_id": categories[category_name].id,
                    "registration_number": registration,
                    "brand": brand,
                    "model": model,
                    "manufacturing_year": year,
                    "color": color,
                    "transmission": transmission,
                    "fuel_type": fuel,
                    "seating_capacity": seats,
                    "daily_rate": rate,
                    "description": f"{brand} {model} in {color}, {seats}-seat {transmission.lower()} {fuel.lower()} vehicle.",
                    "vehicle_status": VehicleStatus.AVAILABLE,
                    "image_path": image_paths[registration],
                    "is_active": True,
                },
            )
            vehicle.image_path = image_paths[registration]

        db.commit()
        print("Local seed complete: 5 users, 3 customers, 1 staff member, 5 categories, 5 vehicles")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()
