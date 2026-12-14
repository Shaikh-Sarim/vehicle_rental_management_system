from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_roles
from app.database.session import get_db
from app.models.enums import UserRole
from app.schemas.return_schema import VehicleReturnRequest, VehicleReturnResponse
from app.services.return_service import VehicleReturnService
from app.models.booking import Booking
from app.models.booking_event import BookingEvent
from app.models.enums import BookingStatus


router = APIRouter(tags=["Vehicle Returns"])


def get_return_service(db: Session = Depends(get_db)) -> VehicleReturnService:
    return VehicleReturnService(db)


@router.post("/bookings/{booking_id}/return", response_model=VehicleReturnResponse, dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.STAFF))])
def process_return(
    booking_id: int,
    payload: VehicleReturnRequest,
    service: VehicleReturnService = Depends(get_return_service),
):
    return service.process_return(booking_id, payload.actual_return_date)


@router.post("/bookings/{booking_id}/return-request", dependencies=[Depends(require_roles(UserRole.CUSTOMER))])
def request_return(
    booking_id: int,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    booking = db.get(Booking, booking_id)
    if booking is None:
        raise HTTPException(status_code=404, detail="Booking not found")
    if current_user.customer is None or booking.customer_id != current_user.customer.id:
        raise HTTPException(status_code=403, detail="Insufficient permissions.")
    if booking.booking_status not in {BookingStatus.CONFIRMED, BookingStatus.ACTIVE}:
        raise HTTPException(status_code=400, detail="Booking must be confirmed or active for return")
    db.add(BookingEvent(
        booking_id=booking.id,
        actor_id=current_user.id,
        event_type="return_requested",
        old_status=booking.booking_status.value,
        new_status=booking.booking_status.value,
    ))
    db.commit()
    return {"message": "Return request submitted.", "booking_id": booking.id}
