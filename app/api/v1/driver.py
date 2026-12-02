from typing import List, Optional
from app.core import get_db
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.services.driver_service import DriverService
from app.repositories.driver_repository import DriverRepository
from app.domain.driver.schema import DriverCreate, DriverRead, DriverUpdate


driver_router = APIRouter(prefix="/drivers", tags=["Drivers"])

def get_driver_service(db: Session = Depends(get_db)) -> DriverService:
    return DriverService(DriverRepository(db))

@driver_router.get("/", response_model=List[DriverRead])
def list_drivers(
    name: Optional[str] = Query(default=None),
    age: Optional[int] = Query(default=None, ge=1, le=100),
    phone: Optional[str] = Query(default=None),
    address: Optional[str] = Query(default=None),
    license_number: Optional[str] = Query(default=None),
    status: Optional[bool] = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    service: DriverService = Depends(get_driver_service)
):
    return service.list_driver(
        name = name,
        age = age,
        phone = phone,
        address = address,
        license_number = license_number,
        status = status,
        skip = skip,
        limit = limit
    )

@driver_router.get("/{uuid}", response_model=DriverRead)
def get_driver(uuid: str, service: DriverService = Depends(get_driver_service)):
    return service.get_driver_by_uuid(uuid)

@driver_router.post("/", response_model=DriverRead, status_code=status.HTTP_201_CREATED)
def create_driver(payload: DriverCreate, service: DriverService = Depends(get_driver_service)):
    return service.create_driver(payload)


@driver_router.patch("/{uuid}", response_model=DriverRead)
def update_driver(
    uuid: str,
    payload: DriverUpdate,
    service: DriverService = Depends(get_driver_service),
):
    return service.update_driver(uuid, payload)


@driver_router.delete("/{uuid}", status_code=status.HTTP_204_NO_CONTENT)
def delete_driver(uuid: str, service: DriverService = Depends(get_driver_service)):
    service.delete_driver(uuid)