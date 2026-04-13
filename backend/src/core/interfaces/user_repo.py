from abc import ABC, abstractmethod

from src.core.entities.user import User


class UserRepository(ABC):
    @abstractmethod
    async def find_by_github_id(self, github_id: int) -> User | None: ...

    @abstractmethod
    async def save(self, user: User) -> User: ...
