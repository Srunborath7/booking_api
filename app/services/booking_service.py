import uuid
from datetime import datetime, timezone
from typing import List, Optional

from app.core.enum import BookingStatus, PaymentStatus
from app.core.exception import BadRequestException, ConflictException, NotFoundException
from app.domain.booking.model import Booking, BookingItem, Payment
from app.domain.booking.schema import (
    BookingCreate,
    BookingItemCreate,
    BookingUpdate,
    PaymentBase,
    PaymentUpdate,
)
from app.domain.customer.model import Customer
from app.domain.driver.model import Driver
from app.domain.hotel.model import Hotel
from app.domain.room.model import Room
from app.domain.vehicles.model import Vehicles
from app.repositories.booking_repository import BookingRepository
from app.services.base.base_service import BaseService


class BookingService(BaseService[Booking, BookingRepository]):
    """Business logic for managing bookings, booking items, and payments."""

    def __init__(self, repository: BookingRepository) -> None:
        super().__init__(repository)

    def _generate_booking_code(self) -> str:
        date_part = datetime.now(timezone.utc).strftime("%Y%m%d")
        while True:
            suffix = uuid.uuid4().hex[:6].upper()
            code = f"BK-{date_part}-{suffix}"
            if not self.repository.get_by_booking_code(code):
                return code

    def _validate_item_targets(self, item: BookingItemCreate) -> None:
        if item.room_id is not None and not self.repository.exists_by_id(Room, item.room_id):
            raise NotFoundException("Room not found")
        if item.vehicle_id is not None and not self.repository.exists_by_id(Vehicles, item.vehicle_id):
            raise NotFoundException("Vehicle not found")
        if item.driver_id is not None and not self.repository.exists_by_id(Driver, item.driver_id):
            raise NotFoundException("Driver not found")

    def _build_booking_item(self, item: BookingItemCreate, booking_id: Optional[int] = None) -> BookingItem:
        self._validate_item_targets(item)
        subtotal = item.subtotal if item.subtotal > 0 else round(item.quantity * item.unit_price, 2)
        return BookingItem(
            booking_id=booking_id,
            item_type=item.item_type.value,
            room_id=item.room_id,
            vehicle_id=item.vehicle_id,
            driver_id=item.driver_id,
            quantity=item.quantity,
            unit_price=item.unit_price,
            subtotal=subtotal,
        )

    def _recalculate_total_price(self, booking: Booking) -> Booking:
        total = round(sum(item.subtotal for item in booking.items), 2)
        return self.repository.update(booking, {"total_price": total})

    def _sync_payment_status(self, booking: Booking) -> None:
        paid_total = sum(
            p.amount for p in booking.payments if p.status == PaymentStatus.PAID.value
        )
        refunded_total = sum(
            p.amount for p in booking.payments if p.status == PaymentStatus.REFUNDED.value
        )
        if booking.total_price > 0 and paid_total >= booking.total_price:
            new_status = PaymentStatus.PAID.value
        elif refunded_total > 0 and paid_total == 0:
            new_status = PaymentStatus.REFUNDED.value
        elif refunded_total > 0 and paid_total > 0:
            new_status = PaymentStatus.PARTIALLY_REFUNDED.value
        else:
            new_status = PaymentStatus.PENDING.value

        if booking.payment_status != new_status:
            self.repository.update(booking, {"payment_status": new_status})

    def create_booking(self, payload: BookingCreate) -> Booking:
        if not self.repository.exists_by_id(Customer, payload.customer_id):
            raise NotFoundException("Customer not found")
        if payload.hotel_id is not None and not self.repository.exists_by_id(Hotel, payload.hotel_id):
            raise NotFoundException("Hotel not found")

        if payload.booking_code:
            if self.repository.get_by_booking_code(payload.booking_code):
                raise ConflictException("Booking code already exists")
            booking_code = payload.booking_code
        else:
            booking_code = self._generate_booking_code()

        booking_items = [self._build_booking_item(item) for item in payload.items]
        total_price = round(sum(item.subtotal for item in booking_items), 2)

        booking = Booking(
            booking_code=booking_code,
            customer_id=payload.customer_id,
            hotel_id=payload.hotel_id,
            check_in_date=payload.check_in_date,
            check_out_date=payload.check_out_date,
            guests_count=payload.guests_count,
            total_price=total_price,
            notes=payload.notes,
            items=booking_items,
        )
        return self.repository.create(booking)

    def get_booking_by_uuid(self, booking_uuid: str) -> Booking:
        booking = self.repository.get_by_uuid(booking_uuid)
        if not booking:
            raise NotFoundException("Booking not found")
        return booking

    def get_booking_by_code(self, booking_code: str) -> Booking:
        booking = self.repository.get_by_booking_code(booking_code)
        if not booking:
            raise NotFoundException("Booking not found")
        return booking

    def list_bookings(
        self,
        customer_id: Optional[int] = None,
        hotel_id: Optional[int] = None,
        booking_status: Optional[BookingStatus] = None,
        payment_status: Optional[PaymentStatus] = None,
        booking_code: Optional[str] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Booking]:
        return self.repository.list_filtered(
            customer_id=customer_id,
            hotel_id=hotel_id,
            status=booking_status.value if booking_status else None,
            payment_status=payment_status.value if payment_status else None,
            booking_code=booking_code,
            skip=skip,
            limit=limit,
        )

    def update_booking(self, booking_uuid: str, payload: BookingUpdate) -> Booking:
        booking = self.get_booking_by_uuid(booking_uuid)
        updates = payload.model_dump(exclude_unset=True)

        if "hotel_id" in updates and updates["hotel_id"] is not None:
            if not self.repository.exists_by_id(Hotel, updates["hotel_id"]):
                raise NotFoundException("Hotel not found")

        new_check_in = updates.get("check_in_date", booking.check_in_date)
        new_check_out = updates.get("check_out_date", booking.check_out_date)
        if new_check_out <= new_check_in:
            raise BadRequestException("check_out_date must be after check_in_date")

        if "status" in updates and updates["status"] is not None:
            status_val = updates["status"]
            updates["status"] = status_val.value if isinstance(status_val, BookingStatus) else status_val
            if updates["status"] == BookingStatus.CANCELLED.value and "cancelled_at" not in updates:
                updates["cancelled_at"] = datetime.now(timezone.utc)

        if "payment_status" in updates and updates["payment_status"] is not None:
            pay_val = updates["payment_status"]
            updates["payment_status"] = pay_val.value if isinstance(pay_val, PaymentStatus) else pay_val

        return self.repository.update(booking, updates)

    def delete_booking(self, booking_uuid: str) -> None:
        booking = self.get_booking_by_uuid(booking_uuid)
        self.repository.delete(booking)

    def add_booking_item(self, booking_uuid: str, payload: BookingItemCreate) -> Booking:
        booking = self.get_booking_by_uuid(booking_uuid)
        item = self._build_booking_item(payload, booking_id=booking.id)
        self.repository.add_item(item)
        self.repository.session.refresh(booking)
        return self._recalculate_total_price(booking)

    def remove_booking_item(self, booking_uuid: str, item_uuid: str) -> Booking:
        booking = self.get_booking_by_uuid(booking_uuid)
        item = self.repository.get_item_by_uuid(item_uuid)
        if not item or item.booking_id != booking.id:
            raise NotFoundException("Booking item not found")
        self.repository.delete_item(item)
        self.repository.session.refresh(booking)
        return self._recalculate_total_price(booking)

    def add_payment(self, booking_uuid: str, payload: PaymentBase) -> Payment:
        booking = self.get_booking_by_uuid(booking_uuid)
        if payload.transaction_ref and self.repository.get_payment_by_transaction_ref(
            payload.transaction_ref
        ):
            raise ConflictException("Transaction reference already exists")

        paid_at = payload.paid_at
        if payload.status == PaymentStatus.PAID and paid_at is None:
            paid_at = datetime.now(timezone.utc)

        payment = Payment(
            booking_id=booking.id,
            amount=payload.amount,
            payment_method=payload.payment_method.value,
            status=payload.status.value,
            transaction_ref=payload.transaction_ref,
            paid_at=paid_at,
        )
        created = self.repository.add_payment(payment)
        self.repository.session.refresh(booking)
        self._sync_payment_status(booking)
        return created

    def update_payment(
        self, booking_uuid: str, payment_uuid: str, payload: PaymentUpdate
    ) -> Payment:
        booking = self.get_booking_by_uuid(booking_uuid)
        payment = self.repository.get_payment_by_uuid(payment_uuid)
        if not payment or payment.booking_id != booking.id:
            raise NotFoundException("Payment not found")

        updates = payload.model_dump(exclude_unset=True)
        if (
            "transaction_ref" in updates
            and updates["transaction_ref"]
            and updates["transaction_ref"] != payment.transaction_ref
        ):
            if self.repository.get_payment_by_transaction_ref(updates["transaction_ref"]):
                raise ConflictException("Transaction reference already exists")

        if "status" in updates and updates["status"] is not None:
            status_val = updates["status"]
            updates["status"] = status_val.value if isinstance(status_val, PaymentStatus) else status_val
            if updates["status"] == PaymentStatus.PAID.value and "paid_at" not in updates and payment.paid_at is None:
                updates["paid_at"] = datetime.now(timezone.utc)

        updated = self.repository.update_payment(payment, updates)
        self.repository.session.refresh(booking)
        self._sync_payment_status(booking)
        return updated
