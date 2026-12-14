from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import require_roles
from app.database.session import get_db
from app.models.enums import UserRole
from app.repositories.customer_repository import CustomerRepository
from app.repositories.user_repository import UserRepository
from app.schemas.customer import CustomerCreate, CustomerResponse, CustomerUpdate
from app.services.customer_service import CustomerService


router = APIRouter(tags=["Customers"])


def get_customer_service(db: Session = Depends(get_db)) -> CustomerService:
    return CustomerService(CustomerRepository(db), UserRepository(db))


@router.post("/customers", response_model=CustomerResponse)
def register_customer(payload: CustomerCreate, service: CustomerService = Depends(get_customer_service)):
    return service.create(payload)


@router.get("/customers", response_model=list[CustomerResponse], dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.STAFF))])
def list_customers(service: CustomerService = Depends(get_customer_service)):
    return service.list()


@router.get("/customers/{customer_id}", response_model=CustomerResponse, dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.STAFF))])
def get_customer(customer_id: int, service: CustomerService = Depends(get_customer_service)):
    return service.get(customer_id)


@router.patch("/customers/{customer_id}", response_model=CustomerResponse, dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.STAFF))])
def update_customer(customer_id: int, payload: CustomerUpdate, service: CustomerService = Depends(get_customer_service)):
    return service.update(customer_id, payload)
