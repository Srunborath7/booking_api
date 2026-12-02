from typing import Optional, List
from app.repositories.driver_repository import DriverRepository
from app.services.base.base_service import BaseService
from app.domain.driver.model import Driver
from app.domain.driver.schema import DriverCreate, DriverUpdate
from app.core.exception import NotFoundException, ConflictException


class DriverService(BaseService[Driver, DriverRepository]):

    def __init__(self, repository: DriverRepository) -> None:
        super().__init__(repository)

    def list_driver(
        self,
        name: Optional[str] = None,
        age: Optional[int] = None,
        phone: Optional[str] = None,
        address: Optional[str] = None,
        license_number: Optional[str] = None,
        status: Optional[bool] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[Driver]:
        return self.repository.list_all(
            name = name,
            age = age,
            phone = phone,
            address = address,
            license_number = license_number,
            status = status,
            skip = skip,
            limit = limit
        )

    def get_driver_by_uuid(self, uuid: str) -> Driver:
        driver = self.repository.get_by_uuid(uuid)
        if not driver:
            raise NotFoundException("Driver Not Found!")
        return driver

    def create_driver(self, payload: DriverCreate) -> Driver:
        if self.repository.get_by_name(payload.name):
            raise ConflictException("Driver name already exists")
        if payload.phone and self.repository.get_by_phone(payload.phone):
            raise ConflictException("Driver phone already exists")
        if self.repository.get_license_number(payload.license_number):
            raise ConflictException("Driver license number already exists")
        driver = Driver(**payload.model_dump())
        return self.repository.create(driver)

    def update_driver(self, uuid: str, payload: DriverUpdate) -> Driver:
        driver = self.get_driver_by_uuid(uuid)
        updates = payload.model_dump(exclude_unset=True)

        if (
            "name" in updates
            and updates["name"] != driver.name
            and self.repository.get_by_name(updates["name"])
        ):
            raise ConflictException("Driver name already exists")
        if "phone" in updates and updates["phone"] and updates["phone"] != driver.phone:
            raise ConflictException("Driver phone already exists")
        if "license_number" in updates and updates["license_number"] != driver.license_number:
            raise ConflictException("Driver license number already exists")

        return self.repository.update(driver, updates)

    def delete_driver(self, uuid: str) -> None:
        driver = self.get_driver_by_uuid(uuid)
        self.repository.delete(driver)