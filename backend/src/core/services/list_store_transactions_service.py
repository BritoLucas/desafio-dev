from __future__ import annotations

from dataclasses import dataclass

from src.core.entities.transaction import PaginatedTransactions, TransactionFilters
from src.core.interfaces.transaction_repo import TransactionRepository


@dataclass
class ListStoreTransactionsService:
    transaction_repo: TransactionRepository

    async def handle(
        self,
        store_name: str,
        page: int,
        page_size: int,
        filters: TransactionFilters,
    ) -> PaginatedTransactions:
        items, total = await self.transaction_repo.find_transactions_by_store(
            store_name, page, page_size, filters
        )
        return PaginatedTransactions(
            page=page, page_size=page_size, total=total, items=items
        )
