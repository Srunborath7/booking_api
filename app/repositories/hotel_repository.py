from typing import List, Optional

from sqlalchemy import select

from app.domain.hotel.model import Hotel
from app.repositories.base.base_repository import BaseRepository


class HotelRepository(BaseRepository[Hotel]):
    """Repository for Hotel persistence operations."""

    model_class = Hotel

    def get_by_name(self, name: str) -> Optional[Hotel]:
        stmt = select(Hotel).where(Hotel.name == name)
        return self.session.execute(stmt).scalars().first()

    def get_by_email(self, email: str) -> Optional[Hotel]:
        stmt = select(Hotel).where(Hotel.email == email)
        return self.session.execute(stmt).scalars().first()

    def get_by_phone(self, phone: str) -> Optional[Hotel]:
        stmt = select(Hotel).where(Hotel.phone == phone)
        return self.session.execute(stmt).scalars().first()

    def list_filtered(
        self,
        city: Optional[str] = None,
        country: Optional[str] = None,
        min_star_rating: Optional[int] = None,
        status: Optional[bool] = None,
        always_open: Optional[bool] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Hotel]:
        stmt = select(Hotel)
        if city is not None:
            stmt = stmt.where(Hotel.city == city)
        if country is not None:
            stmt = stmt.where(Hotel.country == country)
        if min_star_rating is not None:
            stmt = stmt.where(Hotel.star_rating >= min_star_rating)
        if status is not None:
            stmt = stmt.where(Hotel.status == status)
        if always_open is not None:
            stmt = stmt.where(Hotel.always_open == always_open)
        stmt = stmt.offset(skip).limit(limit)
        return list(self.session.execute(stmt).scalars().all())
