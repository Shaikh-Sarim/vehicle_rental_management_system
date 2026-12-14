from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import Decimal
from uuid import uuid4


@dataclass
class PaymentRequest:
    amount: Decimal
    reference: str | None = None


@dataclass
class PaymentResult:
    successful: bool
    transaction_reference: str
    provider_message: str


class PaymentProcessor(ABC):
    @abstractmethod
    def process(self, request: PaymentRequest) -> PaymentResult:
        pass


class CardPaymentAdapter(PaymentProcessor):
    def process(self, request: PaymentRequest) -> PaymentResult:
        if request.amount <= 0:
            return PaymentResult(False, str(uuid4()), "Card payment rejected: invalid amount")
        return PaymentResult(True, str(uuid4()), "Simulated card payment successful")


class WalletPaymentAdapter(PaymentProcessor):
    def process(self, request: PaymentRequest) -> PaymentResult:
        if request.amount > Decimal("5000"):
            return PaymentResult(False, str(uuid4()), "Simulated wallet limit exceeded")
        return PaymentResult(True, str(uuid4()), "Simulated wallet payment successful")


class BankTransferAdapter(PaymentProcessor):
    def process(self, request: PaymentRequest) -> PaymentResult:
        if request.reference is None:
            return PaymentResult(False, str(uuid4()), "Simulated bank reference required")
        return PaymentResult(True, str(uuid4()), "Simulated bank transfer successful")
