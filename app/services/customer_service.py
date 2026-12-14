from fastapi import HTTPException, status

from app.core.security import hash_password
from app.models.customer import Customer
from app.models.enums import UserRole
from app.models.user import User
from app.repositories.customer_repository import CustomerRepository
from app.repositories.user_repository import UserRepository


class CustomerService:
    def __init__(self, customers: CustomerRepository, users: UserRepository):
        self.customers = customers
        self.users = users

    def create(self, payload) -> Customer:
        email = payload.email.strip().lower()
        license_number = payload.driving_license_number.strip().upper()

        if self.users.get_by_email(email) is not None:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already exists.")
        if self.customers.get_by_license(license_number) is not None:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Driving license already exists.")

        user = User(
            full_name=payload.full_name.strip(),
            email=email,
            password_hash=hash_password(payload.password),
            role=UserRole.CUSTOMER,
        )
        self.users.add(user)
        customer = Customer(
            user_id=user.id,
            phone=payload.phone.strip(),
            address=payload.address.strip(),
            driving_license_number=license_number,
            license_expiry=payload.license_expiry,
        )
        return self.customers.add(customer)

    def list(self) -> list[Customer]:
        return self.customers.list()

    def get(self, customer_id: int) -> Customer:
        customer = self.customers.get_by_id(customer_id)
        if customer is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found.")
        return customer

    def update(self, customer_id: int, payload) -> Customer:
        customer = self.get(customer_id)
        changes = payload.model_dump(exclude_unset=True)

        if "driving_license_number" in changes:
            license_number = changes["driving_license_number"].strip().upper()
            existing = self.customers.get_by_license(license_number)
            if existing is not None and existing.id != customer_id:
                raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Driving license already exists.")
            changes["driving_license_number"] = license_number

        for field, value in changes.items():
            setattr(customer, field, value)
        return self.customers.update(customer)
