from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from app.api.dependencies import get_current_user
from app.core.permissions import require_role
from app.core.security import hash_password, verify_password
from app.main import app
from app.models.enums import UserRole


def test_password_hash_round_trip():
    password_hash = hash_password("SecurePass123!")

    assert password_hash != "SecurePass123!"
    assert verify_password("SecurePass123!", password_hash)
    assert not verify_password("WrongPassword", password_hash)


def test_staff_cannot_use_admin_only_permission():
    with pytest.raises(HTTPException) as error:
        require_role(UserRole.STAFF, {UserRole.ADMIN})

    assert error.value.status_code == 403


def test_staff_cannot_access_reports_page_or_api(client, monkeypatch):
    monkeypatch.setitem(
        app.dependency_overrides,
        get_current_user,
        lambda: SimpleNamespace(role=UserRole.STAFF),
    )

    assert client.get("/reports").status_code == 403
    assert client.get("/api/reports/booking-status").status_code == 403
    assert client.get("/api/dashboard").status_code == 200
