from datetime import date

from fastapi import HTTPException, status

from app.models.enums import MaintenanceStatus, VehicleStatus
from app.models.maintenance import Maintenance
from app.repositories.booking_repository import BookingRepository
from app.repositories.maintenance_repository import MaintenanceRepository
from app.repositories.vehicle_repository import VehicleRepository


class MaintenanceService:
    def __init__(self, db, maintenance_repository: MaintenanceRepository, vehicle_repository: VehicleRepository):
        self.db = db
        self.maintenance = maintenance_repository
        self.vehicles = vehicle_repository

    def schedule(self, payload) -> Maintenance:
        vehicle = self.vehicles.get_by_id(payload.vehicle_id)
        if vehicle is None or not vehicle.is_active:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vehicle not found")
        if payload.expected_completion_date < payload.maintenance_date:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Completion date cannot precede maintenance date")

        record = Maintenance(
            vehicle_id=payload.vehicle_id,
            description=payload.description.strip(),
            maintenance_date=payload.maintenance_date,
            expected_completion_date=payload.expected_completion_date,
            cost=payload.cost,
            maintenance_status=MaintenanceStatus.SCHEDULED,
        )
        vehicle.vehicle_status = VehicleStatus.UNDER_MAINTENANCE
        created = self.maintenance.add(record)
        self.db.commit()
        self.db.refresh(created)
        return created

    def list_all(self) -> list[Maintenance]:
        return self.maintenance.list_all()

    def get(self, maintenance_id: int) -> Maintenance:
        record = self.maintenance.get_by_id(maintenance_id)
        if record is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Maintenance record not found")
        return record

    def update(self, maintenance_id: int, payload) -> Maintenance:
        record = self.get(maintenance_id)
        changes = payload.model_dump(exclude_unset=True)

        if "maintenance_status" in changes:
            new_status = changes["maintenance_status"]
            if new_status == MaintenanceStatus.COMPLETED:
                changes["actual_completion_date"] = changes.get("actual_completion_date", date.today())

        for field, value in changes.items():
            setattr(record, field, value)

        vehicle = self.vehicles.get_by_id(record.vehicle_id)
        if record.maintenance_status in {MaintenanceStatus.SCHEDULED, MaintenanceStatus.IN_PROGRESS}:
            if vehicle:
                vehicle.vehicle_status = VehicleStatus.UNDER_MAINTENANCE
        elif record.maintenance_status == MaintenanceStatus.COMPLETED:
            if vehicle:
                active_conflict = BookingRepository(self.db).has_vehicle_conflict(
                    vehicle.id,
                    record.maintenance_date,
                    record.actual_completion_date or date.today(),
                )
                if not active_conflict:
                    vehicle.vehicle_status = VehicleStatus.AVAILABLE

        return self.maintenance.update(record)
