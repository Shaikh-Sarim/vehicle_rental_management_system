from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_roles
from app.database.session import get_db
from app.models.booking import Booking
from app.models.booking_event import BookingEvent
from app.models.enums import BookingStatus, UserRole
from app.schemas.booking import BookingResponse
from app.schemas.return_schema import VehicleReturnRequest, VehicleReturnResponse
from app.services.return_service import VehicleReturnService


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


@router.get(
    "/returns/requests",
    response_model=list[BookingResponse],
    dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.STAFF))],
)
def list_return_requests(db: Session = Depends(get_db)):
    statement = (
        select(Booking)
        .join(BookingEvent, BookingEvent.booking_id == Booking.id)
        .where(
            BookingEvent.event_type == "return_requested",
            Booking.booking_status.in_({BookingStatus.CONFIRMED, BookingStatus.ACTIVE}),
            Booking.actual_return_date.is_(None),
        )
        .distinct()
        .order_by(Booking.created_at.desc())
    )
    return list(db.scalars(statement))


@router.get(
    "/returns/requests/me",
    response_model=list[int],
    dependencies=[Depends(require_roles(UserRole.CUSTOMER))],
)
def list_my_return_requests(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current_user.customer is None:
        return []
    statement = (
        select(BookingEvent.booking_id)
        .join(Booking, Booking.id == BookingEvent.booking_id)
        .where(
            Booking.customer_id == current_user.customer.id,
            BookingEvent.event_type == "return_requested",
        )
        .distinct()
    )
    return list(db.scalars(statement))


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
    existing_request = db.scalar(
        select(BookingEvent.id)
        .where(
            BookingEvent.booking_id == booking.id,
            BookingEvent.event_type == "return_requested",
        )
        .limit(1)
    )
    if existing_request is not None:
        return {"message": "Return request already submitted.", "booking_id": booking.id}
    db.add(BookingEvent(
        booking_id=booking.id,
        actor_id=current_user.id,
        event_type="return_requested",
        old_status=booking.booking_status.value,
        new_status=booking.booking_status.value,
    ))
    db.commit()
    return {"message": "Return request submitted.", "booking_id": booking.id}
