from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class DriverBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    age: Optional[int] = Field(default=18, ge=18, le=120)
    phone: Optional[str] = Field(default=None, min_length=1, max_length=12)
    address: str = Field(..., min_length=1, max_length=255)
    license_number: str = Field(..., min_length=1, max_length=50)
    status: bool = True


class DriverCreate(DriverBase):
    pass


class DriverUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    age: Optional[int] = Field(default=None, ge=18, le=120)
    phone: Optional[str] = Field(default=None, min_length=1, max_length=12)
    address: Optional[str] = Field(default=None, min_length=1, max_length=255)
    license_number: Optional[str] = Field(default=None, min_length=1, max_length=50)
    status: Optional[bool] = None


class DriverRead(DriverBase):
    id: int
    uuid: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
