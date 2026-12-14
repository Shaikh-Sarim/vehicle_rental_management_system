from fastapi import HTTPException, status

from app.models.enums import PaymentStatus
from app.patterns.adapter.payment import BankTransferAdapter, CardPaymentAdapter, PaymentRequest, WalletPaymentAdapter
from app.models.payment import Payment
from app.repositories.payment_repository import PaymentRepository


class PaymentService:
    def __init__(self, payments: PaymentRepository):
        self.payments = payments

    def list_all(self) -> list[Payment]:
        return self.payments.list_all()

    def list_for_booking(self, booking_id: int) -> list[Payment]:
        return self.payments.list_for_booking(booking_id)

    def process(self, booking_id: int, payment_method) -> Payment:
        payment = self.payments.get_for_booking(booking_id)
        if payment is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Payment record not found")
        if payment.payment_status != PaymentStatus.PENDING:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Payment is not pending")

        if payment_method.value == "card":
            processor = CardPaymentAdapter()
        elif payment_method.value == "wallet":
            processor = WalletPaymentAdapter()
        else:
            processor = BankTransferAdapter()

        result = processor.process(PaymentRequest(payment.amount))
        payment.payment_method = payment_method
        payment.payment_status = PaymentStatus.SUCCESSFUL if result.successful else PaymentStatus.FAILED
        payment.transaction_reference = result.transaction_reference
        return self.payments.update(payment)

    def refund(self, payment_id: int) -> Payment:
        payment = self.payments.get_by_id(payment_id)
        if payment is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Payment not found")
        if payment.payment_status != PaymentStatus.SUCCESSFUL:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only successful payments can be refunded")
        payment.payment_status = PaymentStatus.REFUNDED
        return self.payments.update(payment)
