from typing import List, Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core import BookingStatus, PaymentStatus, get_db
from app.domain.booking.schema import (
    BookingCreate,
    BookingItemCreate,
    BookingRead,
    BookingUpdate,
    PaymentBase,
    PaymentRead,
    PaymentUpdate,
)
from app.repositories.booking_repository import BookingRepository
from app.services.booking_service import BookingService

booking_router = APIRouter(prefix="/bookings", tags=["Bookings"])


def get_booking_service(db: Session = Depends(get_db)) -> BookingService:
    return BookingService(BookingRepository(db))


@booking_router.post("/", response_model=BookingRead, status_code=status.HTTP_201_CREATED)
def create_booking(
    payload: BookingCreate,
    service: BookingService = Depends(get_booking_service),
):
    return service.create_booking(payload)


@booking_router.get("/", response_model=List[BookingRead])
def list_bookings(
    customer_id: Optional[int] = Query(default=None, ge=1),
    hotel_id: Optional[int] = Query(default=None, ge=1),
    booking_status: Optional[BookingStatus] = Query(default=None, alias="status"),
    payment_status: Optional[PaymentStatus] = Query(default=None),
    booking_code: Optional[str] = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    service: BookingService = Depends(get_booking_service),
):
    return service.list_bookings(
        customer_id=customer_id,
        hotel_id=hotel_id,
        booking_status=booking_status,
        payment_status=payment_status,
        booking_code=booking_code,
        skip=skip,
        limit=limit,
    )


@booking_router.get("/code/{booking_code}", response_model=BookingRead)
def get_booking_by_code(
    booking_code: str,
    service: BookingService = Depends(get_booking_service),
):
    return service.get_booking_by_code(booking_code)


@booking_router.get("/{booking_uuid}", response_model=BookingRead)
def get_booking(
    booking_uuid: str,
    service: BookingService = Depends(get_booking_service),
):
    return service.get_booking_by_uuid(booking_uuid)


@booking_router.patch("/{booking_uuid}", response_model=BookingRead)
def update_booking(
    booking_uuid: str,
    payload: BookingUpdate,
    service: BookingService = Depends(get_booking_service),
):
    return service.update_booking(booking_uuid, payload)


@booking_router.delete("/{booking_uuid}", status_code=status.HTTP_204_NO_CONTENT)
def delete_booking(
    booking_uuid: str,
    service: BookingService = Depends(get_booking_service),
):
    service.delete_booking(booking_uuid)


@booking_router.post(
    "/{booking_uuid}/items",
    response_model=BookingRead,
    status_code=status.HTTP_201_CREATED,
)
def add_booking_item(
    booking_uuid: str,
    payload: BookingItemCreate,
    service: BookingService = Depends(get_booking_service),
):
    return service.add_booking_item(booking_uuid, payload)


@booking_router.delete("/{booking_uuid}/items/{item_uuid}", response_model=BookingRead)
def remove_booking_item(
    booking_uuid: str,
    item_uuid: str,
    service: BookingService = Depends(get_booking_service),
):
    return service.remove_booking_item(booking_uuid, item_uuid)


@booking_router.post(
    "/{booking_uuid}/payments",
    response_model=PaymentRead,
    status_code=status.HTTP_201_CREATED,
)
def add_payment(
    booking_uuid: str,
    payload: PaymentBase,
    service: BookingService = Depends(get_booking_service),
):
    return service.add_payment(booking_uuid, payload)


@booking_router.patch(
    "/{booking_uuid}/payments/{payment_uuid}",
    response_model=PaymentRead,
)
def update_payment(
    booking_uuid: str,
    payment_uuid: str,
    payload: PaymentUpdate,
    service: BookingService = Depends(get_booking_service),
):
    return service.update_payment(booking_uuid, payment_uuid, payload)
