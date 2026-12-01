from datetime import date
from typing import List, Optional

from sqlalchemy import or_, select

from app.domain.auth.model import AuthAccount
from app.domain.customer.model import Customer
from app.repositories.base.base_repository import BaseRepository


class CustomerRepository(BaseRepository[Customer]):

    model_class = Customer

    def get_by_name(self, name:str) -> Optional[Customer]:
        search = f"%{name}%"
        stmt = select(Customer).where(
            or_(
                Customer.first_name.ilike(search),
                Customer.last_name.ilike(search)
            )
        )
        return self.session.execute(stmt).scalars().first()

    def get_by_email(self, email:str) -> Optional[Customer]:
        stmt = select(Customer).where(Customer.email == email)
        return self.session.execute(stmt).scalars().first()
    
    def get_by_phone(self, phone: str) -> Optional[Customer]:
        stmt = select(Customer).where(Customer.phone == phone)
        return self.session.execute(stmt).scalars().first()

    def get_by_auth_account_id(self, auth_account_id: int) -> Optional[Customer]:
        stmt = select(Customer).where(Customer.auth_account_id == auth_account_id)
        return self.session.execute(stmt).scalars().first()

    def auth_account_exists(self, auth_account_id: int) -> bool:
        stmt = select(AuthAccount.id).where(AuthAccount.id == auth_account_id)
        return self.session.execute(stmt).scalar_one_or_none() is not None

    def list_filtered(
        self,
        city: Optional[str] = None,
        country: Optional[str] = None,
        date_of_birth: Optional[date] = None,
        is_account: Optional[bool] = None,
        is_active: Optional[bool] = None,
        skip: int = 0,
        limit: int = 100,
    )-> List[Customer]:
        stmt = select(Customer)
        if city is not None:
            stmt = stmt.where(Customer.city == city)
        if country is not None:
            stmt = stmt.where(Customer.country == country)
        if date_of_birth is not None:
            stmt = stmt.where(Customer.date_of_birth == date_of_birth)
        if is_account is not None:
            stmt = stmt.where(Customer.is_account == is_account)
        if is_active is not None:
            stmt = stmt.where(Customer.is_active == is_active)
        stmt = stmt.offset(skip).limit(limit)
        return list(self.session.execute(stmt).scalars().all())
