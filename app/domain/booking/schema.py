from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.core.enum import BookingItemType, BookingStatus, PaymentMethod, PaymentStatus


class BookingItemBase(BaseModel):
    item_type: BookingItemType
    room_id: Optional[int] = Field(default=None, ge=1)
    vehicle_id: Optional[int] = Field(default=None, ge=1)
    driver_id: Optional[int] = Field(default=None, ge=1)
    quantity: int = Field(default=1, ge=1)
    unit_price: float = Field(default=0.0, ge=0)
    subtotal: float = Field(default=0.0, ge=0)

    @model_validator(mode="after")
    def validate_item_target(self) -> "BookingItemBase":
        target_map = {
            BookingItemType.ROOM: self.room_id,
            BookingItemType.VEHICLE: self.vehicle_id,
            BookingItemType.DRIVER: self.driver_id,
        }
        if target_map[self.item_type] is None:
            raise ValueError(f"{self.item_type.value}_id is required when item_type is '{self.item_type.value}'")
        return self


class BookingItemCreate(BookingItemBase):
    pass


class BookingItemRead(BookingItemBase):
    id: int
    uuid: str
    booking_id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class PaymentBase(BaseModel):
    amount: float = Field(..., gt=0)
    payment_method: PaymentMethod
    status: PaymentStatus = PaymentStatus.PENDING
    transaction_ref: Optional[str] = Field(default=None, max_length=100)
    paid_at: Optional[datetime] = None


class PaymentCreate(PaymentBase):
    booking_id: int = Field(..., ge=1)


class PaymentUpdate(BaseModel):
    status: Optional[PaymentStatus] = None
    transaction_ref: Optional[str] = Field(default=None, max_length=100)
    paid_at: Optional[datetime] = None


class PaymentRead(PaymentBase):
    id: int
    uuid: str
    booking_id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class BookingBase(BaseModel):
    customer_id: int = Field(..., ge=1)
    hotel_id: Optional[int] = Field(default=None, ge=1)
    check_in_date: datetime
    check_out_date: datetime
    guests_count: int = Field(default=1, ge=1)
    notes: Optional[str] = None

    @model_validator(mode="after")
    def validate_dates(self) -> "BookingBase":
        if self.check_out_date <= self.check_in_date:
            raise ValueError("check_out_date must be after check_in_date")
        return self


class BookingCreate(BookingBase):
    booking_code: Optional[str] = Field(default=None, min_length=1, max_length=50)
    items: List[BookingItemCreate] = Field(default_factory=list)


class BookingUpdate(BaseModel):
    hotel_id: Optional[int] = Field(default=None, ge=1)
    check_in_date: Optional[datetime] = None
    check_out_date: Optional[datetime] = None
    guests_count: Optional[int] = Field(default=None, ge=1)
    status: Optional[BookingStatus] = None
    payment_status: Optional[PaymentStatus] = None
    notes: Optional[str] = None
    cancelled_at: Optional[datetime] = None

    @model_validator(mode="after")
    def validate_dates(self) -> "BookingUpdate":
        if self.check_in_date and self.check_out_date and self.check_out_date <= self.check_in_date:
            raise ValueError("check_out_date must be after check_in_date")
        return self


class BookingRead(BookingBase):
    id: int
    uuid: str
    booking_code: str
    total_price: float
    status: BookingStatus
    payment_status: PaymentStatus
    cancelled_at: Optional[datetime] = None
    items: List[BookingItemRead] = Field(default_factory=list)
    payments: List[PaymentRead] = Field(default_factory=list)
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
