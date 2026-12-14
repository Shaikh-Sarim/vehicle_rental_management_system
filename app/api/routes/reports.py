from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import require_roles
from app.database.session import get_db
from app.models.enums import UserRole
from app.services.report_service import ReportService


router = APIRouter(tags=["Reports"])


def get_report_service(db: Session = Depends(get_db)) -> ReportService:
    return ReportService(db)


@router.get("/dashboard", dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.STAFF))])
def dashboard(service: ReportService = Depends(get_report_service)):
    return service.dashboard()


@router.get("/reports/booking-status", dependencies=[Depends(require_roles(UserRole.ADMIN))])
def booking_status_distribution(service: ReportService = Depends(get_report_service)):
    return service.booking_status_distribution()
