from typing import List, Optional

from sqlalchemy import func, select

from app.domain.room.model import Room, RoomType
from app.repositories.base.base_repository import BaseRepository


class RoomRepository(BaseRepository[Room]):
    """Repository for Room persistence operations."""

    model_class = Room

    def get_by_name(self, name: str) -> Optional[Room]:
        stmt = select(Room).where(Room.name == name)
        return self.session.execute(stmt).scalars().first()

    def get_by_room_type(
        self, room_type_id: int, skip: int = 0, limit: int = 100
    ) -> List[Room]:
        stmt = (
            select(Room)
            .where(Room.room_type_id == room_type_id)
            .offset(skip)
            .limit(limit)
        )
        return list(self.session.execute(stmt).scalars().all())

    def get_by_is_available(
        self, is_available: bool = True, skip: int = 0, limit: int = 100
    ) -> List[Room]:
        stmt = (
            select(Room)
            .where(Room.is_available == is_available)
            .offset(skip)
            .limit(limit)
        )
        return list(self.session.execute(stmt).scalars().all())

    def count_by_room_type(self, room_type_id: int) -> int:
        stmt = select(func.count(Room.id)).where(Room.room_type_id == room_type_id)
        return self.session.execute(stmt).scalar_one()


class RoomTypeRepository(BaseRepository[RoomType]):
    """Repository for RoomType persistence operations."""

    model_class = RoomType

    def get_by_name(self, name: str) -> Optional[RoomType]:
        stmt = select(RoomType).where(RoomType.name == name)
        return self.session.execute(stmt).scalars().first()

    def get_by_base_price(
        self,
        max_price: float,
        min_price: float = 0.0,
        skip: int = 0,
        limit: int = 100,
    ) -> List[RoomType]:
        stmt = (
            select(RoomType)
            .where(RoomType.base_price >= min_price, RoomType.base_price <= max_price)
            .offset(skip)
            .limit(limit)
        )
        return list(self.session.execute(stmt).scalars().all())

    def get_by_capacity(
        self, min_capacity: int, skip: int = 0, limit: int = 100
    ) -> List[RoomType]:
        stmt = (
            select(RoomType)
            .where(RoomType.capacity >= min_capacity)
            .offset(skip)
            .limit(limit)
        )
        return list(self.session.execute(stmt).scalars().all())
