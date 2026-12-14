from fastapi import HTTPException, status

from app.models.vehicle import Vehicle
from app.repositories.vehicle_category_repository import VehicleCategoryRepository
from app.repositories.vehicle_repository import VehicleRepository


class VehicleService:
    def __init__(self, vehicles: VehicleRepository, categories: VehicleCategoryRepository):
        self.vehicles = vehicles
        self.categories = categories

    def create(self, payload) -> Vehicle:
        category = self.categories.get_by_id(payload.category_id)
        if category is None or not category.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="A valid active category is required.")

        registration = payload.registration_number.strip().upper()
        if self.vehicles.get_by_registration(registration) is not None:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Vehicle registration already exists.")

        vehicle = Vehicle(**payload.model_dump(exclude={"registration_number"}), registration_number=registration)
        return self.vehicles.add(vehicle)

    def list(self, status_filter: str | None = None, category_id: int | None = None) -> list[Vehicle]:
        return self.vehicles.list(status=status_filter, category_id=category_id)

    def get(self, vehicle_id: int) -> Vehicle:
        vehicle = self.vehicles.get_by_id(vehicle_id)
        if vehicle is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vehicle not found.")
        return vehicle

    def update(self, vehicle_id: int, payload) -> Vehicle:
        vehicle = self.get(vehicle_id)
        changes = payload.model_dump(exclude_unset=True)

        if "category_id" in changes:
            category = self.categories.get_by_id(changes["category_id"])
            if category is None or not category.is_active:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="A valid active category is required.")

        if "registration_number" in changes:
            registration = changes["registration_number"].strip().upper()
            existing = self.vehicles.get_by_registration(registration)
            if existing is not None and existing.id != vehicle_id:
                raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Vehicle registration already exists.")
            changes["registration_number"] = registration

        for field, value in changes.items():
            setattr(vehicle, field, value)
        return self.vehicles.update(vehicle)

    def deactivate(self, vehicle_id: int) -> Vehicle:
        vehicle = self.get(vehicle_id)
        return self.vehicles.deactivate(vehicle)
