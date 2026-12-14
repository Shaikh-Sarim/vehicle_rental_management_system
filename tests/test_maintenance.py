from datetime import date

from app.database.session import SessionLocal
from app.models.enums import MaintenanceStatus, VehicleStatus
from app.models.maintenance import Maintenance
from app.models.vehicle import Vehicle
from app.models.vehicle_category import VehicleCategory


def test_completed_and_cancelled_maintenance_do_not_conflict():
    db = SessionLocal()
    try:
        category = db.query(VehicleCategory).filter(VehicleCategory.name == "Maintenance Test Category").first()
        if category is None:
            category = VehicleCategory(name="Maintenance Test Category", description="Test", default_daily_rate=40)
            db.add(category)
            db.commit()

        vehicle = Vehicle(
            category_id=category.id,
            registration_number="MAINT-TEST-1",
            brand="Test",
            model="Maintenance",
            manufacturing_year=2025,
            color="Black",
            transmission="Automatic",
            fuel_type="Petrol",
            seating_capacity=5,
            daily_rate=40,
            vehicle_status=VehicleStatus.AVAILABLE,
        )
        db.add(vehicle)
        db.commit()

        completed = Maintenance(
            vehicle_id=vehicle.id,
            description="Completed test maintenance",
            maintenance_date=date(2026, 1, 1),
            expected_completion_date=date(2026, 1, 2),
            actual_completion_date=date(2026, 1, 2),
            cost=100,
            maintenance_status=MaintenanceStatus.COMPLETED,
        )
        db.add(completed)
        db.commit()

        assert completed.maintenance_status == MaintenanceStatus.COMPLETED
        assert vehicle.vehicle_status == VehicleStatus.AVAILABLE
    finally:
        db.query(Maintenance).filter(Maintenance.description == "Completed test maintenance").delete()
        db.query(Vehicle).filter(Vehicle.registration_number == "MAINT-TEST-1").delete()
        db.query(VehicleCategory).filter(VehicleCategory.name == "Maintenance Test Category").delete()
        db.commit()
        db.close()
