from typing import Any, Generic, List, Optional, Type, TypeVar

from sqlalchemy import select
from sqlalchemy.orm import Session

ModelT = TypeVar("ModelT")


class BaseRepository(Generic[ModelT]):
    """Generic synchronous SQLAlchemy repository."""

    model_class: Type[ModelT]

    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_id(self, id: int) -> Optional[ModelT]:
        stmt = select(self.model_class).where(self.model_class.id == id)
        return self.session.execute(stmt).scalars().first()

    def get_by_uuid(self, uuid: str) -> Optional[ModelT]:
        stmt = select(self.model_class).where(self.model_class.uuid == uuid)
        return self.session.execute(stmt).scalars().first()

    def list_all(self, skip: int = 0, limit: int = 100) -> List[ModelT]:
        stmt = select(self.model_class).offset(skip).limit(limit)
        return list(self.session.execute(stmt).scalars().all())

    def create(self, obj: ModelT) -> ModelT:
        self.session.add(obj)
        self.session.commit()
        self.session.refresh(obj)
        return obj

    def update(self, obj: ModelT, data: dict[str, Any]) -> ModelT:
        for key, value in data.items():
            setattr(obj, key, value)
        self.session.commit()
        self.session.refresh(obj)
        return obj

    def delete(self, obj: ModelT) -> None:
        self.session.delete(obj)
        self.session.commit()
