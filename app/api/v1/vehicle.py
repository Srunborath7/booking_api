from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.core import get_db
from typing import List, Optional
from app.services.vehicle_service import VehiclesService
from app.repositories.vehecle_repository import VehiclesRepository
from app.domain.vehicles.schema import VehiclesCreate, VehiclesRead, VehiclesUpdate



vehicle_router = APIRouter(prefix="/vehicle", tags=["Vehicle"])

def get_vehicle_service(db: Session = Depends(get_db)) -> VehiclesService:
    return VehiclesService(VehiclesRepository(db))


@vehicle_router.post("/", response_model=VehiclesRead, status_code=status.HTTP_201_CREATED)
def create_vehicle(
    payload: VehiclesCreate,
    service: VehiclesService = Depends(get_vehicle_service),
):
    return service.create_vehicle(payload)


@vehicle_router.get("/{uuid}", response_model=VehiclesRead)
def get_vehicle(uuid: str, service: VehiclesService = Depends(get_vehicle_service)):
    return service.get_vehicle_by_uuid(uuid)


@vehicle_router.get("/", response_model=List[VehiclesRead])
def list_vehicle(
    name: Optional[str] = Query(default=None),
    brand: Optional[str] = Query(default=None),
    model: Optional[str] = Query(default=None),
    year: Optional[int] = Query(default=None),
    license_plate: Optional[str] = Query(default=None),
    vehicle_type: Optional[str] = Query(default=None),
    color: Optional[str] = Query(default=None),
    seats: Optional[int] = Query(default=None,ge=1, le=25),
    price_per_day: Optional[float] = Query(default=None),
    is_available: Optional[bool] = Query(default=None),
    is_active: Optional[bool] = Query(default=None, alias="status"),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    service: VehiclesService = Depends(get_vehicle_service)
):
    return service.list_vehicle(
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
@vehicle_router.patch("/{uuid}", response_model=VehiclesRead)
def update_vehicle(
    vehicle_uuid: str,
    payload: VehiclesUpdate,
    service: VehiclesService = Depends(get_vehicle_service)
):
    return service.update_vehicle(vehicle_uuid, payload)

@vehicle_router.delete("/{uuid}",  status_code=status.HTTP_204_NO_CONTENT)
def delete_vehicle(vehicle_uuid: str, service: VehiclesService = Depends(get_vehicle_service)):
    service.delete_vehicle(vehicle_uuid)