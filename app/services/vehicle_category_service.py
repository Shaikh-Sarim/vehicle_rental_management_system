from fastapi import HTTPException, status

from app.models.vehicle_category import VehicleCategory
from app.repositories.vehicle_category_repository import VehicleCategoryRepository


class VehicleCategoryService:
    def __init__(self, categories: VehicleCategoryRepository):
        self.categories = categories

    def create(self, payload) -> VehicleCategory:
        name = payload.name.strip()
        if self.categories.get_by_name(name) is not None:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Category name already exists.")

        category = VehicleCategory(**payload.model_dump(exclude={"name"}), name=name)
        return self.categories.add(category)

    def list(self) -> list[VehicleCategory]:
        return self.categories.list_active()

    def get(self, category_id: int) -> VehicleCategory:
        category = self.categories.get_by_id(category_id)
        if category is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found.")
        return category

    def update(self, category_id: int, payload) -> VehicleCategory:
        category = self.get(category_id)
        changes = payload.model_dump(exclude_unset=True)

        if "name" in changes:
            name = changes["name"].strip()
            existing = self.categories.get_by_name(name)
            if existing is not None and existing.id != category_id:
                raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Category name already exists.")
            changes["name"] = name

        for field, value in changes.items():
            setattr(category, field, value)
        return self.categories.update(category)
