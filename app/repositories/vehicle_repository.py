from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.vehicle import Vehicle


class VehicleRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, vehicle_id: int) -> Vehicle | None:
        return self.db.get(Vehicle, vehicle_id)

    def get_by_registration(self, registration_number: str) -> Vehicle | None:
        statement = select(Vehicle).where(Vehicle.registration_number == registration_number.upper())
        return self.db.scalar(statement)

    def list(self, status: str | None = None, category_id: int | None = None) -> list[Vehicle]:
        statement = select(Vehicle).where(Vehicle.is_active.is_(True)).order_by(Vehicle.id)
        if status:
            statement = statement.where(Vehicle.vehicle_status == status)
        if category_id:
            statement = statement.where(Vehicle.category_id == category_id)
        return list(self.db.scalars(statement))

    def add(self, vehicle: Vehicle) -> Vehicle:
        self.db.add(vehicle)
        self.db.commit()
        self.db.refresh(vehicle)
        return vehicle

    def update(self, vehicle: Vehicle) -> Vehicle:
        self.db.commit()
        self.db.refresh(vehicle)
        return vehicle

    def deactivate(self, vehicle: Vehicle) -> Vehicle:
        vehicle.is_active = False
        return self.update(vehicle)
