from typing import Optional, List
from app.core.exception import ConflictException
from app.domain.vehicles.model import Vehicles
from app.domain.vehicles.schema import VehiclesCreate, VehiclesUpdate
from app.services.base.base_service import BaseService
from app.repositories.vehecle_repository import VehiclesRepository
from app.core.exception import NotFoundException


class VehiclesService(BaseService[Vehicles, VehiclesRepository]):

    def __init__(self, repository: VehiclesRepository) -> None:
        super().__init__(repository)

    def create_vehicle(self, payload: VehiclesCreate) -> Vehicles:
        if self.repository.get_by_license_plate(payload.license_plate):
            raise ConflictException("Vehicle license plate already exists")
        vehicle = Vehicles(**payload.model_dump())
        return self.repository.create(vehicle)

    def get_vehicle_by_uuid(self, uuid: str) -> Vehicles:
        vehicle = self.repository.get_by_uuid(uuid)
        if not vehicle:
            raise NotFoundException("Vehicle Not Found")
        return vehicle

    def list_vehicle(
        self,
        name: Optional[str] = None,
        brand: Optional[str] = None,
        model: Optional[str] = None,
        year: Optional[int] = None,
        license_plate: Optional[str] = None,
        vehicle_type: Optional[str] = None,
        color: Optional[str] = None,
        seats: Optional[int] = None,
        price_per_day: Optional[float] = None,
        is_available: Optional[bool] = None,
        is_active: Optional[bool] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[Vehicles]:
        return self.repository.list_filtered(
            name = name,
            brand = brand,
            model = model,
            year = year,
            license_plate = license_plate,
            vehicle_type = vehicle_type,
            color = color,
            seats = seats,
            price_per_day = price_per_day,
            is_available = is_available,
            is_active = is_active,
            skip = skip,
            limit = limit
        )
    def update_vehicle(self,uuid: str, payload: VehiclesUpdate) -> Vehicles:
        vehicle = self.get_vehicle_by_uuid(uuid)
        update = payload.model_dump(exclude_unset=True)

        if (
            "license_plate" in update
            and update["license_plate"] != vehicle.license_plate
            and self.repository.get_by_license_plate(update["license_plate"])
        ):
            raise ConflictException("License Plate already exists")
        return self.repository.update(vehicle, update)

    def delete_vehicle(self, uuid: str) -> None:
        vehicle = self.get_vehicle_by_uuid(uuid)
        self.repository.delete(vehicle)