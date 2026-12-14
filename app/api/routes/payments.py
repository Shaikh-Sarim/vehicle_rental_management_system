from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_roles
from app.database.session import get_db
from app.models.enums import UserRole
from app.repositories.payment_repository import PaymentRepository
from app.schemas.payment import PaymentProcess, PaymentResponse
from app.services.payment_service import PaymentService
from app.repositories.booking_repository import BookingRepository


router = APIRouter(tags=["Payments"])


def get_payment_service(db: Session = Depends(get_db)) -> PaymentService:
    return PaymentService(PaymentRepository(db))


@router.get("/payments", response_model=list[PaymentResponse], dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.STAFF))])
def list_payments(service: PaymentService = Depends(get_payment_service)):
    return service.list_all()


@router.get("/payments/me", response_model=list[PaymentResponse], dependencies=[Depends(require_roles(UserRole.CUSTOMER))])
def list_my_payments(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current_user.customer is None:
        return []
    from sqlalchemy import select
    from app.models.booking import Booking
    from app.models.payment import Payment
    statement = (
        select(Payment)
        .join(Booking, Payment.booking_id == Booking.id)
        .where(Booking.customer_id == current_user.customer.id)
        .order_by(Payment.id.desc())
    )
    return list(db.scalars(statement))


@router.get("/payments/booking/{booking_id}", response_model=list[PaymentResponse], dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.STAFF, UserRole.CUSTOMER))])
def list_booking_payments(
    booking_id: int,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
    service: PaymentService = Depends(get_payment_service),
):
    if current_user.role == UserRole.CUSTOMER:
        booking = BookingRepository(db).get_by_id(booking_id)
        if booking is None or current_user.customer is None or booking.customer_id != current_user.customer.id:
            raise HTTPException(status_code=403, detail="Insufficient permissions.")
    return service.list_for_booking(booking_id)


@router.post("/payments/booking/{booking_id}/process", response_model=PaymentResponse, dependencies=[Depends(require_roles(UserRole.CUSTOMER, UserRole.ADMIN, UserRole.STAFF))])
def process_payment(
    booking_id: int,
    payload: PaymentProcess,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
    service: PaymentService = Depends(get_payment_service),
):
    if current_user.role == UserRole.CUSTOMER:
        booking = BookingRepository(db).get_by_id(booking_id)
        if booking is None or current_user.customer is None or booking.customer_id != current_user.customer.id:
            raise HTTPException(status_code=403, detail="Insufficient permissions.")
    return service.process(booking_id, payload.payment_method)


@router.post("/payments/{payment_id}/refund", response_model=PaymentResponse, dependencies=[Depends(require_roles(UserRole.ADMIN))])
def refund_payment(payment_id: int, service: PaymentService = Depends(get_payment_service)):
    return service.refund(payment_id)
