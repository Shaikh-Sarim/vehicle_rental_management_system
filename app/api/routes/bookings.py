from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_roles
from app.database.session import get_db
from app.models.enums import UserRole
from app.repositories.booking_repository import BookingRepository
from app.schemas.booking import BookingCreate, BookingResponse
from app.services.booking_service import BookingService


router = APIRouter(tags=["Bookings"])


def get_booking_service(db: Session = Depends(get_db)) -> BookingService:
    return BookingService(db)


@router.post("/bookings", response_model=BookingResponse, dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.STAFF, UserRole.CUSTOMER))])
def create_booking(
    payload: BookingCreate,
    current_user=Depends(get_current_user),
    service: BookingService = Depends(get_booking_service),
):
    if current_user.role == UserRole.CUSTOMER:
        if current_user.customer is None:
            raise HTTPException(status_code=400, detail="Customer profile is required")
        payload.customer_id = current_user.customer.id
    return service.create(payload)


@router.get("/bookings/me", response_model=list[BookingResponse], dependencies=[Depends(require_roles(UserRole.CUSTOMER))])
def list_my_bookings(current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    from app.repositories.booking_repository import BookingRepository

    customer = current_user.customer
    if customer is None:
        return []
    return BookingRepository(db).list_for_customer(customer.id)


@router.get("/bookings", response_model=list[BookingResponse], dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.STAFF))])
def list_bookings(db: Session = Depends(get_db)):
    from sqlalchemy import select
    from app.models.booking import Booking
    return list(db.scalars(select(Booking).order_by(Booking.created_at.desc())))


@router.get("/bookings/{booking_id}", response_model=BookingResponse, dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.STAFF, UserRole.CUSTOMER))])
def get_booking(
    booking_id: int,
    current_user=Depends(get_current_user),
    service: BookingService = Depends(get_booking_service),
):
    booking = service.get(booking_id)
    if current_user.role == UserRole.CUSTOMER and (
        current_user.customer is None or booking.customer_id != current_user.customer.id
    ):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")
    return booking


@router.post("/bookings/{booking_id}/approve", response_model=BookingResponse, dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.STAFF))])
def approve_booking(booking_id: int, service: BookingService = Depends(get_booking_service)):
    return service.approve(booking_id)


@router.post("/bookings/{booking_id}/activate", response_model=BookingResponse, dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.STAFF))])
def activate_booking(booking_id: int, service: BookingService = Depends(get_booking_service)):
    return service.activate(booking_id)


@router.post("/bookings/{booking_id}/cancel", response_model=BookingResponse, dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.STAFF, UserRole.CUSTOMER))])
def cancel_booking(
    booking_id: int,
    current_user=Depends(get_current_user),
    service: BookingService = Depends(get_booking_service),
):
    booking = service.get(booking_id)
    if current_user.role == UserRole.CUSTOMER and (
        current_user.customer is None or booking.customer_id != current_user.customer.id
    ):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")
    return service.cancel(booking_id)


@router.post("/bookings/{booking_id}/reject", response_model=BookingResponse, dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.STAFF))])
def reject_booking(booking_id: int, service: BookingService = Depends(get_booking_service)):
    return service.reject(booking_id)
