from typing import List, Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core import get_db
from app.domain.hotel.schema import HotelCreate, HotelRead, HotelUpdate
from app.repositories.hotel_repository import HotelRepository
from app.services.hotel_service import HotelService

hotel_router = APIRouter(prefix="/hotels", tags=["Hotels"])


def get_hotel_service(db: Session = Depends(get_db)) -> HotelService:
    return HotelService(HotelRepository(db))


@hotel_router.post("/", response_model=HotelRead, status_code=status.HTTP_201_CREATED)
def create_hotel(
    payload: HotelCreate,
    service: HotelService = Depends(get_hotel_service),
):
    return service.create_hotel(payload)


@hotel_router.get("/", response_model=List[HotelRead])
def list_hotels(
    city: Optional[str] = Query(default=None),
    country: Optional[str] = Query(default=None),
    min_star_rating: Optional[int] = Query(default=None, ge=1, le=5),
    hotel_status: Optional[bool] = Query(default=None, alias="status"),
    always_open: Optional[bool] = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    service: HotelService = Depends(get_hotel_service),
):
    return service.list_hotels(
        city=city,
        country=country,
        min_star_rating=min_star_rating,
        hotel_status=hotel_status,
        always_open=always_open,
        skip=skip,
        limit=limit,
    )


@hotel_router.get("/{hotel_uuid}", response_model=HotelRead)
def get_hotel(
    hotel_uuid: str,
    service: HotelService = Depends(get_hotel_service),
):
    return service.get_hotel_by_uuid(hotel_uuid)


@hotel_router.patch("/{hotel_uuid}", response_model=HotelRead)
def update_hotel(
    hotel_uuid: str,
    payload: HotelUpdate,
    service: HotelService = Depends(get_hotel_service),
):
    return service.update_hotel(hotel_uuid, payload)


@hotel_router.delete("/{hotel_uuid}", status_code=status.HTTP_204_NO_CONTENT)
def delete_hotel(
    hotel_uuid: str,
    service: HotelService = Depends(get_hotel_service),
):
    service.delete_hotel(hotel_uuid)
