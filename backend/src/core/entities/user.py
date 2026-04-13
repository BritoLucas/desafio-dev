from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass
class User:
    id: UUID
    github_id: int
    username: str
    email: str | None
    created_at: datetime
