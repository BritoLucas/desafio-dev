from abc import ABC, abstractmethod

from src.core.entities.transaction import StoreSummary, Transaction, TransactionFilters, TransactionType


class TransactionRepository(ABC):
    @abstractmethod
    async def find_all_types(self) -> list[TransactionType]: ...

    @abstractmethod
    async def save_all(self, transactions: list[Transaction]) -> list[Transaction]: ...

    @abstractmethod
    async def find_existing_hashes(self, hashes: set[str]) -> set[str]: ...

    @abstractmethod
    async def find_stores_paginated(
        self, page: int, page_size: int, search: str | None
    ) -> tuple[list[StoreSummary], int]: ...

    @abstractmethod
    async def find_transactions_by_store(
        self, store_name: str, page: int, page_size: int, filters: TransactionFilters
    ) -> tuple[list[Transaction], int]: ...
