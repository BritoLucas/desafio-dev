from __future__ import annotations

from datetime import timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.entities.user import User
from src.core.interfaces.user_repo import UserRepository
from src.data.models import UserORM


class PostgresUserRepository(UserRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def find_by_github_id(self, github_id: int) -> User | None:
        result = await self._session.execute(
            select(UserORM).where(UserORM.github_id == github_id)
        )
        orm = result.scalar_one_or_none()
        return self._to_entity(orm) if orm else None

    async def save(self, user: User) -> User:
        orm = UserORM(
            id=user.id,
            github_id=user.github_id,
            username=user.username,
            email=user.email,
            created_at=user.created_at,
        )
        self._session.add(orm)
        await self._session.commit()
        return user

    def _to_entity(self, orm: UserORM) -> User:
        created_at = (
            orm.created_at.replace(tzinfo=timezone.utc)
            if orm.created_at.tzinfo is None
            else orm.created_at
        )
        return User(
            id=orm.id,
            github_id=orm.github_id,
            username=orm.username,
            email=orm.email,
            created_at=created_at,
        )
