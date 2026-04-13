from __future__ import annotations

from dataclasses import dataclass

from src.core.entities.transaction import PaginatedStoreSummary
from src.core.interfaces.transaction_repo import TransactionRepository


@dataclass
class ListStoresService:
    transaction_repo: TransactionRepository

    async def handle(
        self, page: int, page_size: int, search: str | None
    ) -> PaginatedStoreSummary:
        items, total = await self.transaction_repo.find_stores_paginated(
            page, page_size, search
        )
        return PaginatedStoreSummary(
            page=page, page_size=page_size, total=total, items=items
        )
