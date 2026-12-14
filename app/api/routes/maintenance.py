from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import require_roles
from app.database.session import get_db
from app.models.enums import UserRole
from app.repositories.maintenance_repository import MaintenanceRepository
from app.repositories.vehicle_repository import VehicleRepository
from app.schemas.maintenance import MaintenanceCreate, MaintenanceResponse, MaintenanceUpdate
from app.services.maintenance_service import MaintenanceService


router = APIRouter(tags=["Maintenance"])


def get_maintenance_service(db: Session = Depends(get_db)) -> MaintenanceService:
    return MaintenanceService(
        db,
        MaintenanceRepository(db),
        VehicleRepository(db),
    )


@router.get("/maintenance", response_model=list[MaintenanceResponse], dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.STAFF))])
def list_maintenance(service: MaintenanceService = Depends(get_maintenance_service)):
    return service.list_all()


@router.post("/maintenance", response_model=MaintenanceResponse, dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.STAFF))])
def schedule_maintenance(payload: MaintenanceCreate, service: MaintenanceService = Depends(get_maintenance_service)):
    return service.schedule(payload)


@router.get("/maintenance/{maintenance_id}", response_model=MaintenanceResponse, dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.STAFF))])
def get_maintenance(maintenance_id: int, service: MaintenanceService = Depends(get_maintenance_service)):
    return service.get(maintenance_id)


@router.patch("/maintenance/{maintenance_id}", response_model=MaintenanceResponse, dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.STAFF))])
def update_maintenance(maintenance_id: int, payload: MaintenanceUpdate, service: MaintenanceService = Depends(get_maintenance_service)):
    return service.update(maintenance_id, payload)
