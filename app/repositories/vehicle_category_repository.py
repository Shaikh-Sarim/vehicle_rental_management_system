from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.vehicle_category import VehicleCategory


class VehicleCategoryRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, category_id: int) -> VehicleCategory | None:
        return self.db.get(VehicleCategory, category_id)

    def get_by_name(self, name: str) -> VehicleCategory | None:
        statement = select(VehicleCategory).where(VehicleCategory.name == name.strip())
        return self.db.scalar(statement)

    def list_active(self) -> list[VehicleCategory]:
        statement = select(VehicleCategory).where(VehicleCategory.is_active.is_(True)).order_by(VehicleCategory.name)
        return list(self.db.scalars(statement))

    def add(self, category: VehicleCategory) -> VehicleCategory:
        self.db.add(category)
        self.db.commit()
        self.db.refresh(category)
        return category

    def update(self, category: VehicleCategory) -> VehicleCategory:
        self.db.commit()
        self.db.refresh(category)
        return category
