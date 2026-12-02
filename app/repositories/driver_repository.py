from typing import Optional, List
from sqlalchemy import select
from app.domain.driver.model import Driver
from app.repositories.base.base_repository import BaseRepository


class DriverRepository(BaseRepository[Driver]):

    model_class = Driver

    def get_by_name(self, name: str) -> Optional[Driver]:
        stmt = select(Driver).where(Driver.name == name)
        return self.session.execute(stmt).scalars().first()

    def get_by_phone(self, phone: str) -> Optional[Driver]:
        stmt = select(Driver).where(Driver.phone == phone)
        return self.session.execute(stmt).scalars().first()

    def get_license_number(self, license_number: str) -> Optional[Driver]:
        stmt = select(Driver).where(Driver.license_number == license_number)
        return self.session.execute(stmt).scalars().first()

    def list_all(
        self,
        name: Optional[str] = None,
        age: Optional[int] = None,
        phone: Optional[str] = None,
        address: Optional[str] = None,
        license_number: Optional[str] = None,
        status: Optional[bool] = None,
        skip: int = 0,
        limit: int = 100
    )->List[Driver]:
        stmt = select(Driver)
        if name is not None:
            stmt = stmt.where(Driver.name == name)
        if age is not None:
            stmt = stmt.where(Driver.age == age)
        if phone is not None:
            stmt = stmt.where(Driver.phone == phone)
        if address is not None:
            stmt = stmt.where(Driver.address == address)
        if license_number is not None:
            stmt = stmt.where(Driver.license_number == license_number)
        if status is not None:
            stmt = stmt.where(Driver.status == status)
        stmt = stmt.offset(skip).limit(limit)
        return list(self.session.execute(stmt).scalars().all())
    