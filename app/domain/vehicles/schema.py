from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class VehiclesBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    brand: str = Field(..., min_length=1, max_length=100)
    model: str = Field(..., min_length=1, max_length=100)
    year: int = Field(..., ge=1900, le=2100)
    license_plate: str = Field(..., min_length=1, max_length=50)
    vehicle_type: str = Field(..., min_length=1, max_length=50)
    color: Optional[str] = Field(default=None, max_length=50)
    seats: int = Field(default=4, ge=1)
    price_per_day: float = Field(default=0.0, ge=0)
    description: Optional[str] = None
    is_available: bool = True
    is_active: bool = True


class VehiclesCreate(VehiclesBase):
    pass


class VehiclesUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    brand: Optional[str] = Field(default=None, min_length=1, max_length=100)
    model: Optional[str] = Field(default=None, min_length=1, max_length=100)
    year: Optional[int] = Field(default=None, ge=1900, le=2100)
    license_plate: Optional[str] = Field(default=None, min_length=1, max_length=50)
    vehicle_type: Optional[str] = Field(default=None, min_length=1, max_length=50)
    color: Optional[str] = Field(default=None, max_length=50)
    seats: Optional[int] = Field(default=None, ge=1)
    price_per_day: Optional[float] = Field(default=None, ge=0)
    description: Optional[str] = None
    is_available: Optional[bool] = None
    is_active: Optional[bool] = None


class VehiclesRead(VehiclesBase):
    id: int
    uuid: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
