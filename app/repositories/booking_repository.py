from typing import Any, List, Optional, Type

from sqlalchemy import select

from app.domain.booking.model import Booking, BookingItem, Payment
from app.repositories.base.base_repository import BaseRepository


class BookingRepository(BaseRepository[Booking]):
    """Repository for Booking, BookingItem, and Payment persistence operations."""

    model_class = Booking

    def exists_by_id(self, entity_class: Type[Any], entity_id: int) -> bool:
        return self.session.get(entity_class, entity_id) is not None

    def get_by_booking_code(self, booking_code: str) -> Optional[Booking]:
        stmt = select(Booking).where(Booking.booking_code == booking_code)
        return self.session.execute(stmt).scalars().first()

    def list_filtered(
        self,
        customer_id: Optional[int] = None,
        hotel_id: Optional[int] = None,
        status: Optional[str] = None,
        payment_status: Optional[str] = None,
        booking_code: Optional[str] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Booking]:
        stmt = select(Booking)
        if customer_id is not None:
            stmt = stmt.where(Booking.customer_id == customer_id)
        if hotel_id is not None:
            stmt = stmt.where(Booking.hotel_id == hotel_id)
        if status is not None:
            stmt = stmt.where(Booking.status == status)
        if payment_status is not None:
            stmt = stmt.where(Booking.payment_status == payment_status)
        if booking_code is not None:
            stmt = stmt.where(Booking.booking_code == booking_code)
        stmt = stmt.order_by(Booking.id.desc()).offset(skip).limit(limit)
        return list(self.session.execute(stmt).scalars().all())

    def get_item_by_uuid(self, item_uuid: str) -> Optional[BookingItem]:
        stmt = select(BookingItem).where(BookingItem.uuid == item_uuid)
        return self.session.execute(stmt).scalars().first()

    def add_item(self, item: BookingItem) -> BookingItem:
        self.session.add(item)
        self.session.commit()
        self.session.refresh(item)
        return item

    def delete_item(self, item: BookingItem) -> None:
        self.session.delete(item)
        self.session.commit()

    def get_payment_by_uuid(self, payment_uuid: str) -> Optional[Payment]:
        stmt = select(Payment).where(Payment.uuid == payment_uuid)
        return self.session.execute(stmt).scalars().first()

    def get_payment_by_transaction_ref(self, transaction_ref: str) -> Optional[Payment]:
        stmt = select(Payment).where(Payment.transaction_ref == transaction_ref)
        return self.session.execute(stmt).scalars().first()

    def add_payment(self, payment: Payment) -> Payment:
        self.session.add(payment)
        self.session.commit()
        self.session.refresh(payment)
        return payment

    def update_payment(self, payment: Payment, data: dict[str, Any]) -> Payment:
        for key, value in data.items():
            setattr(payment, key, value)
        self.session.commit()
        self.session.refresh(payment)
        return payment
