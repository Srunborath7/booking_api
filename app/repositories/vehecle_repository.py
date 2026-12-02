from typing import Optional, List
from app.repositories.base.base_repository import BaseRepository
from app.domain.vehicles.model import Vehicles
from sqlalchemy import select


class VehiclesRepository(BaseRepository[Vehicles]):

    model_class = Vehicles

    def get_by_name(self, name:str) -> Optional[Vehicles]:
        stmt = select(Vehicles).where(Vehicles.name == name)
        return self.session.execute(stmt).scalars().first()

    def get_by_license_plate(self, license_plate: str) -> Optional[Vehicles]:
        stmt = select(Vehicles).where(Vehicles.license_plate == license_plate)
        return self.session.execute(stmt).scalars().first()

    def get_by_model(self, model: str) -> Optional[Vehicles]:
        stmt = select(Vehicles).where(Vehicles.model == model)
        return self.session.execute(stmt).scalars().first()

    def get_brand(self, brand: str) -> Optional[Vehicles]:
        stmt = select(Vehicles).where(Vehicles.brand == brand)
        return self.session.execute(stmt).scalars().first()

    def get_by_vehicle_type(self, vehicle_type:str) -> Optional[Vehicles]:
        stmt = select(Vehicles).where(Vehicles.vehicle_type == vehicle_type)
        return self.session.execute(stmt).scalars().first()

    def get_by_seats(self, seats:int) -> Optional[Vehicles]:
        stmt = select(Vehicles).where(Vehicles.seats == seats)
        return self.session.execute(stmt).scalars().first()

    def get_by_price_per_day(self, price_per_day:float) -> Optional[Vehicles]:
        stmt = select(Vehicles).where(Vehicles.price_per_day == price_per_day)
        return self.session.execute(stmt).scalars().first()   

    def get_by_is_available(self, is_available:bool) -> Optional[Vehicles]:
        stmt = select(Vehicles).where(Vehicles.is_available == is_available)
        return self.session.execute(stmt).scalars().first() 

    def get_by_is_active(self, is_active:bool) -> Optional[Vehicles]:
        stmt = select(Vehicles).where(Vehicles.is_active == is_active)
        return self.session.execute(stmt).scalars().first() 

    def list_filtered(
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
    )-> List[Vehicles]:
        stmt = select(Vehicles)
        if name is not None:
            stmt = stmt.where(Vehicles.name == name)
        if brand is not None:
            stmt = stmt.where(Vehicles.brand == brand)
        if model is not None:
            stmt = stmt.where(Vehicles.model == model)
        if year is not None:
            stmt = stmt.where(Vehicles.year == year)
        if license_plate is not None:
            stmt = stmt.where(Vehicles.license_plate == license_plate)
        if vehicle_type is not None:
            stmt = stmt.where(Vehicles.vehicle_type == vehicle_type)
        if color is not None:
            stmt = stmt.where(Vehicles.color == color)
        if seats is not None:
            stmt = stmt.where(Vehicles.seats == seats)
        if price_per_day is not None:
            stmt = stmt.where(Vehicles.price_per_day == price_per_day)
        if is_available is not None:
            stmt = stmt.where(Vehicles.is_available == is_available)
        if is_active is not None:
            stmt = stmt.where(Vehicles.is_active == is_active)
        stmt = stmt.offset(skip).limit(limit)
        return list(self.session.execute(stmt).scalars().all())