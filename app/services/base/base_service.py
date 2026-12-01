from typing import Generic, List, Optional, TypeVar

from app.repositories.base.base_repository import BaseRepository

ModelT = TypeVar("ModelT")
RepoT = TypeVar("RepoT", bound=BaseRepository)


class BaseService(Generic[ModelT, RepoT]):
    """Generic service delegating standard CRUD operations to a repository."""

    def __init__(self, repository: RepoT) -> None:
        self.repository = repository

    def get_by_id(self, id: int) -> Optional[ModelT]:
        return self.repository.get_by_id(id)

    def get_by_uuid(self, uuid: str) -> Optional[ModelT]:
        return self.repository.get_by_uuid(uuid)

    def list_all(self, skip: int = 0, limit: int = 100) -> List[ModelT]:
        return self.repository.list_all(skip=skip, limit=limit)

    def delete(self, obj: ModelT) -> None:
        self.repository.delete(obj)
