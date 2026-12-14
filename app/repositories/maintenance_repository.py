from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.enums import MaintenanceStatus
from app.models.maintenance import Maintenance


class MaintenanceRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, maintenance_id: int) -> Maintenance | None:
        return self.db.get(Maintenance, maintenance_id)

    def has_vehicle_conflict(self, vehicle_id: int, start_date, end_date) -> bool:
        active_statuses = {
            MaintenanceStatus.SCHEDULED,
            MaintenanceStatus.IN_PROGRESS,
        }
        statement = select(Maintenance.id).where(
            Maintenance.vehicle_id == vehicle_id,
            Maintenance.maintenance_status.in_(active_statuses),
            Maintenance.maintenance_date <= end_date,
            Maintenance.expected_completion_date >= start_date,
        ).limit(1)
        return self.db.scalar(statement) is not None

    def list_for_vehicle(self, vehicle_id: int) -> list[Maintenance]:
        statement = (
            select(Maintenance)
            .where(Maintenance.vehicle_id == vehicle_id)
            .order_by(Maintenance.maintenance_date.desc())
        )
        return list(self.db.scalars(statement))

    def list_all(self) -> list[Maintenance]:
        statement = select(Maintenance).order_by(Maintenance.maintenance_date.desc())
        return list(self.db.scalars(statement))

    def add(self, maintenance: Maintenance) -> Maintenance:
        self.db.add(maintenance)
        self.db.commit()
        self.db.refresh(maintenance)
        return maintenance

    def update(self, maintenance: Maintenance) -> Maintenance:
        self.db.commit()
        self.db.refresh(maintenance)
        return maintenance
