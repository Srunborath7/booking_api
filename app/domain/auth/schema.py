from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.core.enum import AccountRole


class AuthAccountBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=255)
    email: EmailStr


class AuthAccountCreate(AuthAccountBase):
    password: str = Field(..., min_length=6, max_length=255)
    role: Optional[AccountRole] = AccountRole.CUSTOMER


class AuthAccountUpdate(BaseModel):
    username: Optional[str] = Field(default=None, min_length=3, max_length=255)
    email: Optional[EmailStr] = None
    password: Optional[str] = Field(default=None, min_length=6, max_length=255)
    role: Optional[AccountRole] = None


class AuthAccountRead(BaseModel):
    id: int
    uuid: str
    username: str
    email: EmailStr
    role: AccountRole
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
