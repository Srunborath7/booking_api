from datetime import date
from typing import List, Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core import get_db
from app.domain.customer.schema import CustomerCreate, CustomerRead, CustomerUpdate
from app.repositories.customer_repository import CustomerRepository
from app.services.customer_service import CustomerService

customer_router = APIRouter(prefix="/customers", tags=["Customers"])


def get_customer_service(db: Session = Depends(get_db)) -> CustomerService:
    return CustomerService(CustomerRepository(db))


@customer_router.post("/", response_model=CustomerRead, status_code=status.HTTP_201_CREATED)
def create_customer(
    payload: CustomerCreate,
    service: CustomerService = Depends(get_customer_service),
):
    return service.create_customer(payload)


@customer_router.get("/", response_model=List[CustomerRead])
def list_customers(
    city: Optional[str] = Query(default=None),
    country: Optional[str] = Query(default=None),
    date_of_birth: Optional[date] = Query(default=None),
    is_account: Optional[bool] = Query(default=None),
    is_active: Optional[bool] = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    service: CustomerService = Depends(get_customer_service),
):
    return service.list_customers(
        city=city,
        country=country,
        date_of_birth=date_of_birth,
        is_account=is_account,
        is_active=is_active,
        skip=skip,
        limit=limit,
    )


@customer_router.get("/{customer_uuid}", response_model=CustomerRead)
def get_customer(
    customer_uuid: str,
    service: CustomerService = Depends(get_customer_service),
):
    return service.get_customer_by_uuid(customer_uuid)


@customer_router.patch("/{customer_uuid}", response_model=CustomerRead)
def update_customer(
    customer_uuid: str,
    payload: CustomerUpdate,
    service: CustomerService = Depends(get_customer_service),
):
    return service.update_customer(customer_uuid, payload)


@customer_router.delete("/{customer_uuid}", status_code=status.HTTP_204_NO_CONTENT)
def delete_customer(
    customer_uuid: str,
    service: CustomerService = Depends(get_customer_service),
):
    service.delete_customer(customer_uuid)