from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class RoomTypeBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    base_price: float = Field(default=0.0, ge=0)
    capacity: int = Field(default=1, ge=1)


class RoomTypeCreate(RoomTypeBase):
    pass


class RoomTypeUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    description: Optional[str] = None
    base_price: Optional[float] = Field(default=None, ge=0)
    capacity: Optional[int] = Field(default=None, ge=1)


class RoomTypeRead(RoomTypeBase):
    id: int
    uuid: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class RoomBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    floor: str = Field(..., min_length=1, max_length=100)
    room_type_id: int = Field(..., ge=1)
    is_available: bool = True


class RoomCreate(RoomBase):
    pass


class RoomUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    floor: Optional[str] = Field(default=None, min_length=1, max_length=100)
    room_type_id: Optional[int] = Field(default=None, ge=1)
    is_available: Optional[bool] = None


class RoomRead(RoomBase):
    id: int
    uuid: str
    room_type: Optional[RoomTypeRead] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
