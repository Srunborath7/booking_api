from typing import List, Optional

from app.core.exception import ConflictException, NotFoundException
from app.domain.hotel.model import Hotel
from app.domain.hotel.schema import HotelCreate, HotelUpdate
from app.repositories.hotel_repository import HotelRepository
from app.services.base.base_service import BaseService


class HotelService(BaseService[Hotel, HotelRepository]):
    """Business logic for managing hotels."""

    def __init__(self, repository: HotelRepository) -> None:
        super().__init__(repository)

    def create_hotel(self, payload: HotelCreate) -> Hotel:
        if self.repository.get_by_name(payload.name):
            raise ConflictException("Hotel name already exists")
        if self.repository.get_by_email(payload.email):
            raise ConflictException("Hotel email already exists")
        if self.repository.get_by_phone(payload.phone):
            raise ConflictException("Hotel phone already exists")
        hotel = Hotel(**payload.model_dump())
        return self.repository.create(hotel)

    def get_hotel_by_uuid(self, uuid: str) -> Hotel:
        hotel = self.repository.get_by_uuid(uuid)
        if not hotel:
            raise NotFoundException("Hotel not found")
        return hotel

    def list_hotels(
        self,
        city: Optional[str] = None,
        country: Optional[str] = None,
        min_star_rating: Optional[int] = None,
        hotel_status: Optional[bool] = None,
        always_open: Optional[bool] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Hotel]:
        return self.repository.list_filtered(
            city=city,
            country=country,
            min_star_rating=min_star_rating,
            status=hotel_status,
            always_open=always_open,
            skip=skip,
            limit=limit,
        )

    def update_hotel(self, uuid: str, payload: HotelUpdate) -> Hotel:
        hotel = self.get_hotel_by_uuid(uuid)
        updates = payload.model_dump(exclude_unset=True)

        if "name" in updates and updates["name"] != hotel.name:
            if self.repository.get_by_name(updates["name"]):
                raise ConflictException("Hotel name already exists")
        if "email" in updates and updates["email"] != hotel.email:
            if self.repository.get_by_email(updates["email"]):
                raise ConflictException("Hotel email already exists")
        if "phone" in updates and updates["phone"] != hotel.phone:
            if self.repository.get_by_phone(updates["phone"]):
                raise ConflictException("Hotel phone already exists")

        return self.repository.update(hotel, updates)

    def delete_hotel(self, uuid: str) -> None:
        hotel = self.get_hotel_by_uuid(uuid)
        self.repository.delete(hotel)
