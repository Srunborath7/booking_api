from app.core.config import settings
from app.core.enum import AccountRole
from app.core.exception import ConflictException, NotFoundException, UnauthorizedException
from app.core.security import create_access_token, hash_password, verify_password
from app.domain.auth.model import AuthAccount
from app.domain.auth.schema import (
    AuthAccountCreate,
    AuthAccountUpdate,
    LoginRequest,
    TokenResponse,
)
from app.repositories.auth_repository import AuthRepository
from app.services.base.base_service import BaseService


class AuthService(BaseService[AuthAccount, AuthRepository]):
    """Business logic for managing auth accounts and authentication."""

    def create_account(self, payload: AuthAccountCreate) -> AuthAccount:
        if self.repository.get_by_email(payload.email):
            raise ConflictException("Email already registered")
        if self.repository.get_by_username(payload.username):
            raise ConflictException("Username already taken")

        account = AuthAccount(
            username=payload.username,
            email=payload.email,
            password=hash_password(payload.password),
            role=(payload.role or AccountRole.CUSTOMER).value,
        )
        return self.repository.create(account)

    def login(self, payload: LoginRequest) -> TokenResponse:
        account = self.repository.get_by_email(payload.email)
        if not account or not verify_password(payload.password, account.password):
            raise UnauthorizedException("Invalid email or password")

        token = create_access_token(
            subject=account.uuid,
            extra_claims={
                "email": account.email,
                "username": account.username,
                "role": account.role,
            },
        )
        return TokenResponse(
            access_token=token,
            token_type="bearer",
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        )

    def get_account_by_uuid(self, uuid: str) -> AuthAccount:
        account = self.repository.get_by_uuid(uuid)
        if not account:
            raise NotFoundException("Auth account not found")
        return account

    def update_account(self, uuid: str, payload: AuthAccountUpdate) -> AuthAccount:
        account = self.get_account_by_uuid(uuid)
        updates = payload.model_dump(exclude_unset=True)

        if "email" in updates and updates["email"] != account.email:
            if self.repository.get_by_email(updates["email"]):
                raise ConflictException("Email already registered")

        if "username" in updates and updates["username"] != account.username:
            if self.repository.get_by_username(updates["username"]):
                raise ConflictException("Username already taken")

        if "password" in updates:
            updates["password"] = hash_password(updates["password"])

        if "role" in updates:
            if updates["role"] is None:
                updates.pop("role")
            elif isinstance(updates["role"], AccountRole):
                updates["role"] = updates["role"].value

        return self.repository.update(account, updates)

    def delete_account(self, uuid: str) -> None:
        account = self.get_account_by_uuid(uuid)
        self.repository.delete(account)
