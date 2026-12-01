from typing import List, Optional

from app.core.exception import ConflictException, NotFoundException
from app.domain.room.model import Room, RoomType
from app.domain.room.schema import (
    RoomCreate,
    RoomTypeCreate,
    RoomTypeUpdate,
    RoomUpdate,
)
from app.repositories.room_repository import RoomRepository, RoomTypeRepository
from app.services.base.base_service import BaseService


class RoomTypeService(BaseService[RoomType, RoomTypeRepository]):
    """Business logic for managing room types."""

    def __init__(
        self,
        repository: RoomTypeRepository,
        room_repository: Optional[RoomRepository] = None,
    ) -> None:
        super().__init__(repository)
        self.room_repository = room_repository

    def create_room_type(self, payload: RoomTypeCreate) -> RoomType:
        if self.repository.get_by_name(payload.name):
            raise ConflictException("Room type name already exists")
        room_type = RoomType(**payload.model_dump())
        return self.repository.create(room_type)

    def get_room_type_by_uuid(self, uuid: str) -> RoomType:
        room_type = self.repository.get_by_uuid(uuid)
        if not room_type:
            raise NotFoundException("Room type not found")
        return room_type

    def list_room_types(
        self,
        min_capacity: Optional[int] = None,
        min_price: float = 0.0,
        max_price: Optional[float] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[RoomType]:
        if max_price is not None:
            return self.repository.get_by_base_price(
                max_price=max_price, min_price=min_price, skip=skip, limit=limit
            )
        if min_capacity is not None:
            return self.repository.get_by_capacity(
                min_capacity=min_capacity, skip=skip, limit=limit
            )
        return self.repository.list_all(skip=skip, limit=limit)

    def update_room_type(self, uuid: str, payload: RoomTypeUpdate) -> RoomType:
        room_type = self.get_room_type_by_uuid(uuid)
        updates = payload.model_dump(exclude_unset=True)

        if "name" in updates and updates["name"] != room_type.name:
            if self.repository.get_by_name(updates["name"]):
                raise ConflictException("Room type name already exists")

        return self.repository.update(room_type, updates)

    def delete_room_type(self, uuid: str) -> None:
        room_type = self.get_room_type_by_uuid(uuid)
        if self.room_repository and self.room_repository.count_by_room_type(room_type.id) > 0:
            raise ConflictException("Cannot delete room type while rooms are assigned to it")
        self.repository.delete(room_type)


class RoomService(BaseService[Room, RoomRepository]):
    """Business logic for managing rooms."""

    def __init__(
        self,
        repository: RoomRepository,
        room_type_repository: RoomTypeRepository,
    ) -> None:
        super().__init__(repository)
        self.room_type_repository = room_type_repository

    def create_room(self, payload: RoomCreate) -> Room:
        if self.repository.get_by_name(payload.name):
            raise ConflictException("Room name already exists")
        if not self.room_type_repository.get_by_id(payload.room_type_id):
            raise NotFoundException("Room type not found")
        room = Room(**payload.model_dump())
        return self.repository.create(room)

    def get_room_by_uuid(self, uuid: str) -> Room:
        room = self.repository.get_by_uuid(uuid)
        if not room:
            raise NotFoundException("Room not found")
        return room

    def list_rooms(
        self,
        room_type_id: Optional[int] = None,
        is_available: Optional[bool] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Room]:
        if room_type_id is not None:
            return self.repository.get_by_room_type(
                room_type_id=room_type_id, skip=skip, limit=limit
            )
        if is_available is not None:
            return self.repository.get_by_is_available(
                is_available=is_available, skip=skip, limit=limit
            )
        return self.repository.list_all(skip=skip, limit=limit)

    def update_room(self, uuid: str, payload: RoomUpdate) -> Room:
        room = self.get_room_by_uuid(uuid)
        updates = payload.model_dump(exclude_unset=True)

        if "name" in updates and updates["name"] != room.name:
            if self.repository.get_by_name(updates["name"]):
                raise ConflictException("Room name already exists")

        if "room_type_id" in updates and updates["room_type_id"] != room.room_type_id:
            if not self.room_type_repository.get_by_id(updates["room_type_id"]):
                raise NotFoundException("Room type not found")

        return self.repository.update(room, updates)

    def delete_room(self, uuid: str) -> None:
        room = self.get_room_by_uuid(uuid)
        self.repository.delete(room)
