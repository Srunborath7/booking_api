from typing import List, Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core import get_db
from app.domain.room.schema import (
    RoomCreate,
    RoomRead,
    RoomTypeCreate,
    RoomTypeRead,
    RoomTypeUpdate,
    RoomUpdate,
)
from app.repositories.room_repository import RoomRepository, RoomTypeRepository
from app.services.room_service import RoomService, RoomTypeService

room_type_router = APIRouter(prefix="/room-types", tags=["Room Types"])
room_router = APIRouter(prefix="/rooms", tags=["Rooms"])


def get_room_type_service(db: Session = Depends(get_db)) -> RoomTypeService:
    return RoomTypeService(RoomTypeRepository(db), RoomRepository(db))


def get_room_service(db: Session = Depends(get_db)) -> RoomService:
    return RoomService(RoomRepository(db), RoomTypeRepository(db))


# --- Room Type Endpoints ---


@room_type_router.post(
    "/", response_model=RoomTypeRead, status_code=status.HTTP_201_CREATED
)
def create_room_type(
    payload: RoomTypeCreate,
    service: RoomTypeService = Depends(get_room_type_service),
):
    return service.create_room_type(payload)


@room_type_router.get("/", response_model=List[RoomTypeRead])
def list_room_types(
    min_capacity: Optional[int] = Query(default=None, ge=1),
    min_price: float = Query(default=0.0, ge=0),
    max_price: Optional[float] = Query(default=None, ge=0),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    service: RoomTypeService = Depends(get_room_type_service),
):
    return service.list_room_types(
        min_capacity=min_capacity,
        min_price=min_price,
        max_price=max_price,
        skip=skip,
        limit=limit,
    )


@room_type_router.get("/{room_type_uuid}", response_model=RoomTypeRead)
def get_room_type(
    room_type_uuid: str,
    service: RoomTypeService = Depends(get_room_type_service),
):
    return service.get_room_type_by_uuid(room_type_uuid)


@room_type_router.patch("/{room_type_uuid}", response_model=RoomTypeRead)
def update_room_type(
    room_type_uuid: str,
    payload: RoomTypeUpdate,
    service: RoomTypeService = Depends(get_room_type_service),
):
    return service.update_room_type(room_type_uuid, payload)


@room_type_router.delete("/{room_type_uuid}", status_code=status.HTTP_204_NO_CONTENT)
def delete_room_type(
    room_type_uuid: str,
    service: RoomTypeService = Depends(get_room_type_service),
):
    service.delete_room_type(room_type_uuid)


# --- Room Endpoints ---


@room_router.post("/", response_model=RoomRead, status_code=status.HTTP_201_CREATED)
def create_room(
    payload: RoomCreate,
    service: RoomService = Depends(get_room_service),
):
    return service.create_room(payload)


@room_router.get("/", response_model=List[RoomRead])
def list_rooms(
    room_type_id: Optional[int] = Query(default=None, ge=1),
    is_available: Optional[bool] = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    service: RoomService = Depends(get_room_service),
):
    return service.list_rooms(
        room_type_id=room_type_id,
        is_available=is_available,
        skip=skip,
        limit=limit,
    )


@room_router.get("/{room_uuid}", response_model=RoomRead)
def get_room(
    room_uuid: str,
    service: RoomService = Depends(get_room_service),
):
    return service.get_room_by_uuid(room_uuid)


@room_router.patch("/{room_uuid}", response_model=RoomRead)
def update_room(
    room_uuid: str,
    payload: RoomUpdate,
    service: RoomService = Depends(get_room_service),
):
    return service.update_room(room_uuid, payload)


@room_router.delete("/{room_uuid}", status_code=status.HTTP_204_NO_CONTENT)
def delete_room(
    room_uuid: str,
    service: RoomService = Depends(get_room_service),
):
    service.delete_room(room_uuid)
