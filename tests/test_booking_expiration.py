from datetime import datetime, timezone

from app.services.booking_service import pending_booking_expired


def test_naive_database_timestamp_is_treated_as_utc():
    created_at = datetime(2026, 12, 14, 14, 17)
    now = datetime(2026, 12, 14, 14, 23, tzinfo=timezone.utc)

    assert not pending_booking_expired(created_at, now)


def test_pending_booking_expires_after_thirty_minutes():
    created_at = datetime(2026, 12, 14, 14, 17, tzinfo=timezone.utc)
    now = datetime(2026, 12, 14, 14, 47, tzinfo=timezone.utc)

    assert pending_booking_expired(created_at, now)
