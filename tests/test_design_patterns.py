from datetime import date
from decimal import Decimal

from app.patterns.adapter.payment import CardPaymentAdapter, WalletPaymentAdapter, PaymentRequest
from app.patterns.bridge.pricing import DailyRental, SedanCategory, WeeklyRental
from app.patterns.chain.booking_chain import BookingContext, build_booking_validation_chain
from app.patterns.command.commands import CommandInvoker, CreateBookingCommand


def test_bridge_pricing_combinations():
    category = SedanCategory(Decimal("100.00"))

    assert DailyRental(category).calculate_charge(date(2026, 1, 1), date(2026, 1, 1)) == Decimal("100")
    assert DailyRental(category).calculate_charge(date(2026, 1, 1), date(2026, 1, 3)) == Decimal("300")
    assert WeeklyRental(category).calculate_charge(date(2026, 1, 1), date(2026, 1, 7)) == Decimal("630.00")


def test_payment_adapter_success_and_failure():
    card = CardPaymentAdapter()
    wallet = WalletPaymentAdapter()

    assert card.process(PaymentRequest(Decimal("100"))).successful
    assert not card.process(PaymentRequest(Decimal("0"))).successful
    assert not wallet.process(PaymentRequest(Decimal("6000"))).successful


def test_command_invoker_executes_and_logs_command():
    invoker = CommandInvoker()
    command = CreateBookingCommand(lambda: "booking-1", "Booking created")

    result = invoker.execute(command, "customer@example.com")

    assert result.successful
    assert result.value == "booking-1"
    assert len(invoker.history) == 1


def test_chain_rejects_ineligible_customer_and_passes_valid_request():
    chain = build_booking_validation_chain()

    invalid = BookingContext(customer_active=False)
    valid = BookingContext(
        start_date=date(2026, 1, 1),
        return_date=date(2026, 1, 3),
        vehicle_available=True,
        maintenance_conflict=False,
        payment_valid=True,
    )

    assert not chain.handle(invalid).valid
    assert chain.handle(valid).valid
