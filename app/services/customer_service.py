from datetime import date
from typing import List, Optional

from app.core.exception import BadRequestException, ConflictException, NotFoundException
from app.domain.customer.model import Customer
from app.domain.customer.schema import CustomerCreate, CustomerUpdate
from app.repositories.customer_repository import CustomerRepository
from app.services.base.base_service import BaseService


class CustomerService(BaseService[Customer, CustomerRepository]):
    """Business logic for managing customers."""

    def __init__(self, repository: CustomerRepository) -> None:
        super().__init__(repository)

    def _validate_auth_account_link(
        self,
        is_account: bool,
        auth_account_id: Optional[int],
        current_customer_id: Optional[int] = None,
    ) -> None:
        if auth_account_id is None:
            return
        if not is_account:
            raise BadRequestException("auth_account_id requires is_account to be True")
        if not self.repository.auth_account_exists(auth_account_id):
            raise NotFoundException("Auth account not found")
        existing = self.repository.get_by_auth_account_id(auth_account_id)
        if existing and existing.id != current_customer_id:
            raise ConflictException("Auth account is already linked to another customer")

    def create_customer(self, payload: CustomerCreate) -> Customer:
        if self.repository.get_by_email(payload.email):
            raise ConflictException("Customer email already exists")
        if self.repository.get_by_phone(payload.phone):
            raise ConflictException("Customer phone already exists")
        self._validate_auth_account_link(
            is_account=payload.is_account,
            auth_account_id=payload.auth_account_id,
        )
        customer = Customer(**payload.model_dump())
        return self.repository.create(customer)

    def get_customer_by_uuid(self, uuid: str) -> Customer:
        customer = self.repository.get_by_uuid(uuid)
        if not customer:
            raise NotFoundException("Customer not found")
        return customer

    def list_customers(
        self,
        city: Optional[str] = None,
        country: Optional[str] = None,
        date_of_birth: Optional[date] = None,
        is_account: Optional[bool] = None,
        is_active: Optional[bool] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Customer]:
        return self.repository.list_filtered(
            city=city,
            country=country,
            date_of_birth=date_of_birth,
            is_account=is_account,
            is_active=is_active,
            skip=skip,
            limit=limit,
        )

    def update_customer(self, uuid: str, payload: CustomerUpdate) -> Customer:
        customer = self.get_customer_by_uuid(uuid)
        updates = payload.model_dump(exclude_unset=True)

        if "email" in updates and updates["email"] != customer.email:
            if self.repository.get_by_email(updates["email"]):
                raise ConflictException("Customer email already exists")
        if "phone" in updates and updates["phone"] != customer.phone:
            if self.repository.get_by_phone(updates["phone"]):
                raise ConflictException("Customer phone already exists")

        effective_is_account = updates.get("is_account", customer.is_account)
        effective_auth_account_id = updates.get("auth_account_id", customer.auth_account_id)
        self._validate_auth_account_link(
            is_account=effective_is_account,
            auth_account_id=effective_auth_account_id,
            current_customer_id=customer.id,
        )

        return self.repository.update(customer, updates)

    def delete_customer(self, uuid: str) -> None:
        customer = self.get_customer_by_uuid(uuid)
        self.repository.delete(customer)


    def update_customer(self, uuid: str, payload: CustomerUpdate) -> Customer:
        customer = self.get_customer_by_uuid(uuid)
        updates = payload.model_dump(exclude_unset=True)

        if "email" in updates and updates["email"] != customer.email:
            if self.repository.get_by_email(updates["email"]):
                raise ConflictException("Customer email already exists")
        if "phone" in updates and updates["phone"] != customer.phone:
            if self.repository.get_by_phone(updates["phone"]):
                raise ConflictException("Customer phone already exists")

        effective_is_account = updates.get("is_account", customer.is_account)
        effective_auth_account_id = updates.get("auth_account_id", customer.auth_account_id)
        self._validate_auth_account_link(
            is_account=effective_is_account,
            auth_account_id=effective_auth_account_id,
            current_customer_id=customer.id,
        )

        return self.repository.update(customer, updates)

    def delete_customer(self, uuid: str) -> None:
        customer = self.get_customer_by_uuid(uuid)
        self.repository.delete(customer)