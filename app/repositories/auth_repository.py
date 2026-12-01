from typing import Optional

from sqlalchemy import select

from app.domain.auth.model import AuthAccount
from app.repositories.base.base_repository import BaseRepository


class AuthRepository(BaseRepository[AuthAccount]):
    """Repository for AuthAccount persistence operations."""

    model_class = AuthAccount

    def get_by_email(self, email: str) -> Optional[AuthAccount]:
        stmt = select(AuthAccount).where(AuthAccount.email == email)
        return self.session.execute(stmt).scalars().first()

    def get_by_username(self, username: str) -> Optional[AuthAccount]:
        stmt = select(AuthAccount).where(AuthAccount.username == username)
        return self.session.execute(stmt).scalars().first()
