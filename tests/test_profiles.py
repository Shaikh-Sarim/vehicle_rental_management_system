from datetime import date
from uuid import uuid4

from app.database.session import SessionLocal
from app.models.customer import Customer
from app.models.employee import Employee
from app.models.enums import EmploymentStatus, UserRole
from app.models.user import User
from app.repositories.customer_repository import CustomerRepository
from app.schemas.employee import EmployeeResponse
from app.services.report_service import ReportService


def test_employee_routes_require_admin(client):
    response = client.get("/api/employees")
    assert response.status_code == 401


def test_customer_registration(client):
    db = SessionLocal()
    try:
        response = client.post(
            "/api/customers",
            json={
                "full_name": "Test Customer",
                "email": "test.customer@example.com",
                "password": "SecurePass123!",
                "phone": "555-0100",
                "address": "1 Test Street",
                "driving_license_number": "TEST-DL-001",
                "license_expiry": "2030-12-31",
            },
        )
        assert response.status_code == 200
    finally:
        customer = db.query(Customer).filter(Customer.driving_license_number == "TEST-DL-001").first()
        if customer:
            db.delete(customer)
        user = db.query(User).filter(User.email == "test.customer@example.com").first()
        if user:
            db.delete(user)
        db.commit()
        db.close()


def test_customer_lists_and_dashboard_counts_filter_by_account_role():
    db = SessionLocal()
    suffix = uuid4().hex
    users = [
        User(full_name=f"Customer {suffix}", email=f"customer-{suffix}@example.com", password_hash="hash", role=UserRole.CUSTOMER, is_active=True),
        User(full_name=f"Staff {suffix}", email=f"staff-{suffix}@example.com", password_hash="hash", role=UserRole.STAFF, is_active=True),
        User(full_name=f"Admin {suffix}", email=f"admin-{suffix}@example.com", password_hash="hash", role=UserRole.ADMIN, is_active=True),
    ]
    customers = []
    employees = []
    try:
        db.add_all(users)
        db.flush()
        customers = [
            Customer(user_id=users[0].id, phone="555-1001", address="1 Customer Street", driving_license_number=f"DL-C-{suffix}", license_expiry=date(2032, 1, 1)),
            Customer(user_id=users[1].id, phone="555-1002", address="2 Staff Street", driving_license_number=f"DL-S-{suffix}", license_expiry=date(2032, 1, 1)),
            Customer(user_id=users[2].id, phone="555-1003", address="3 Admin Street", driving_license_number=f"DL-A-{suffix}", license_expiry=date(2032, 1, 1)),
        ]
        employees = [
            Employee(user_id=users[0].id, employee_code=f"EMP-C-{suffix}", department="Test", phone="555-2001", employment_status=EmploymentStatus.ACTIVE),
            Employee(user_id=users[1].id, employee_code=f"EMP-S-{suffix}", department="Test", phone="555-2002", employment_status=EmploymentStatus.ACTIVE),
            Employee(user_id=users[2].id, employee_code=f"EMP-A-{suffix}", department="Test", phone="555-2003", employment_status=EmploymentStatus.ACTIVE),
        ]
        db.add_all(customers + employees)
        db.commit()

        repository = CustomerRepository(db)
        listed_ids = {customer.id for customer in repository.list()}
        assert customers[0].id in listed_ids
        assert customers[1].id not in listed_ids
        assert customers[2].id not in listed_ids
        assert repository.get_by_id(customers[1].id) is None
        assert repository.get_by_id(customers[2].id) is None

        employee_response = EmployeeResponse.model_validate(employees[1])
        assert employee_response.user.full_name == users[1].full_name

        dashboard = ReportService(db).dashboard()
        expected_customer_count = sum(customer.user.role == UserRole.CUSTOMER for customer in db.query(Customer).all())
        expected_staff_count = sum(
            employee.user.role == UserRole.STAFF
            and employee.user.is_active
            and employee.employment_status == EmploymentStatus.ACTIVE
            for employee in db.query(Employee).all()
        )
        assert dashboard["total_customers"] == expected_customer_count
        assert dashboard["total_employees"] == expected_staff_count
    finally:
        for employee in employees:
            db.delete(employee)
        for customer in customers:
            db.delete(customer)
        for user in users:
            db.delete(user)
        db.commit()
        db.close()
