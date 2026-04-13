from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone, timedelta
from uuid import uuid4

import httpx
from jose import jwt

from src.core.entities.user import User
from src.core.exceptions import AuthError
from src.core.interfaces.user_repo import UserRepository


@dataclass
class AuthService:
    user_repo: UserRepository
    http_client: httpx.AsyncClient
    github_client_id: str
    github_client_secret: str
    jwt_secret: str
    jwt_expire_hours: int

    async def handle_github_callback(self, code: str) -> str:
        access_token = await self._exchange_code(code)
        github_data = await self._get_github_user(access_token)
        user = await self._get_or_create_user(github_data)
        return self._emit_jwt(user)

    async def _exchange_code(self, code: str) -> str:
        response = await self.http_client.post(
            "https://github.com/login/oauth/access_token",
            json={
                "client_id": self.github_client_id,
                "client_secret": self.github_client_secret,
                "code": code,
            },
            headers={"Accept": "application/json"},
        )
        if response.status_code != 200:
            raise AuthError("Failed to exchange code with GitHub")
        data = response.json()
        if "access_token" not in data:
            raise AuthError(
                f"GitHub returned error: {data.get('error_description', data)}"
            )
        return data["access_token"]

    async def _get_github_user(self, token: str) -> dict:
        response = await self.http_client.get(
            "https://api.github.com/user",
            headers={"Authorization": f"Bearer {token}"},
        )
        if response.status_code != 200:
            raise AuthError("Failed to fetch GitHub user data")
        return response.json()

    async def _get_or_create_user(self, github_data: dict) -> User:
        github_id = github_data["id"]
        user = await self.user_repo.find_by_github_id(github_id)
        if user:
            return user
        new_user = User(
            id=uuid4(),
            github_id=github_id,
            username=github_data["login"],
            email=github_data.get("email"),
            created_at=datetime.now(timezone.utc),
        )
        return await self.user_repo.save(new_user)

    def _emit_jwt(self, user: User) -> str:
        payload = {
            "user_id": str(user.id),
            "exp": datetime.now(timezone.utc) + timedelta(hours=self.jwt_expire_hours),
        }
        return jwt.encode(payload, self.jwt_secret, algorithm="HS256")
