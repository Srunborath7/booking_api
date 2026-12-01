from typing import List

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core import get_current_account, get_db
from app.domain.auth.model import AuthAccount
from app.domain.auth.schema import (
    AuthAccountCreate,
    AuthAccountRead,
    AuthAccountUpdate,
    LoginRequest,
    TokenResponse,
)
from app.repositories.auth_repository import AuthRepository
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Auth"])


def get_auth_service(db: Session = Depends(get_db)) -> AuthService:
    return AuthService(AuthRepository(db))


@router.post("/login", response_model=TokenResponse)
def login(
    payload: LoginRequest,
    service: AuthService = Depends(get_auth_service),
):
    return service.login(payload)


@router.get("/me", response_model=AuthAccountRead)
def read_current_account(
    current_account: AuthAccount = Depends(get_current_account),
):
    return current_account


@router.post("/", response_model=AuthAccountRead, status_code=status.HTTP_201_CREATED)
def create_account(
    payload: AuthAccountCreate,
    service: AuthService = Depends(get_auth_service),
):
    return service.create_account(payload)


@router.get("/", response_model=List[AuthAccountRead])
def list_accounts(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    service: AuthService = Depends(get_auth_service),
):
    return service.list_all(skip=skip, limit=limit)


@router.get("/{account_uuid}", response_model=AuthAccountRead)
def get_account(
    account_uuid: str,
    service: AuthService = Depends(get_auth_service),
):
    return service.get_account_by_uuid(account_uuid)


@router.patch("/{account_uuid}", response_model=AuthAccountRead)
def update_account(
    account_uuid: str,
    payload: AuthAccountUpdate,
    service: AuthService = Depends(get_auth_service),
):
    return service.update_account(account_uuid, payload)


@router.delete("/{account_uuid}", status_code=status.HTTP_204_NO_CONTENT)
def delete_account(
    account_uuid: str,
    service: AuthService = Depends(get_auth_service),
):
    service.delete_account(account_uuid)
