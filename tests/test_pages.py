from types import SimpleNamespace

from app.api.dependencies import get_current_user
from app.main import app
from app.models.enums import UserRole


def test_login_page_renders(client):
    response = client.get("/login")

    assert response.status_code == 200
    assert "Welcome back" in response.text


def test_signup_page_renders(client):
    response = client.get("/signup")

    assert response.status_code == 200
    assert "Create account" in response.text
    assert 'id="toggle-signup-password"' in response.text


def test_role_specific_dashboards_render(client):
    assert client.get("/admin/dashboard").status_code == 401
    assert client.get("/staff/dashboard").status_code == 401
    assert client.get("/customer/dashboard").status_code == 401


def test_dashboard_requires_authentication(client):
    response = client.get("/dashboard")

    assert response.status_code == 401


def test_vehicle_page_renders(client):
    response = client.get("/vehicles")
    assert response.status_code == 401


def test_management_pages_render(client):
    for path in ("/customers", "/maintenance", "/payments", "/reports"):
        response = client.get(path)
        assert response.status_code == 401


def test_customer_staff_management_is_on_customers_page(client, monkeypatch):
    monkeypatch.setitem(
        app.dependency_overrides,
        get_current_user,
        lambda: SimpleNamespace(role=UserRole.ADMIN),
    )

    response = client.get("/customers")

    assert response.status_code == 200
    assert "Registered Customers" in response.text
    assert "Registered Staff" in response.text
    assert 'id="add-staff-button"' in response.text
    assert client.get("/employees").status_code == 404


def test_booking_page_renders(client):
    response = client.get("/bookings")
    assert response.status_code == 401
