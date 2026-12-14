from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.customer import Customer
from app.models.enums import UserRole
from app.models.user import User


class CustomerRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, customer_id: int) -> Customer | None:
        statement = (
            select(Customer)
            .join(User, Customer.user_id == User.id)
            .where(Customer.id == customer_id, User.role == UserRole.CUSTOMER)
        )
        return self.db.scalar(statement)

    def get_by_user_id(self, user_id: int) -> Customer | None:
        statement = (
            select(Customer)
            .join(User, Customer.user_id == User.id)
            .where(Customer.user_id == user_id, User.role == UserRole.CUSTOMER)
        )
        return self.db.scalar(statement)

    def get_by_license(self, license_number: str) -> Customer | None:
        statement = select(Customer).where(Customer.driving_license_number == license_number.upper())
        return self.db.scalar(statement)

    def list(self) -> list[Customer]:
        statement = (
            select(Customer)
            .join(User, Customer.user_id == User.id)
            .where(User.role == UserRole.CUSTOMER)
            .order_by(Customer.id)
        )
        return list(self.db.scalars(statement))

    def add(self, customer: Customer) -> Customer:
        self.db.add(customer)
        self.db.commit()
        self.db.refresh(customer)
        return customer

    def update(self, customer: Customer) -> Customer:
        self.db.commit()
        self.db.refresh(customer)
        return customer
