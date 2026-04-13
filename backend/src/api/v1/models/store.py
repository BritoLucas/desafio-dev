from decimal import Decimal

from pydantic import BaseModel

from src.api.v1.models.cnab import TransactionResponse


class StoreSummaryResponse(BaseModel):
    store_name: str
    store_owner: str
    balance: Decimal


class PaginatedStoreSummaryResponse(BaseModel):
    page: int
    page_size: int
    total: int
    items: list[StoreSummaryResponse]


class PaginatedTransactionsResponse(BaseModel):
    page: int
    page_size: int
    total: int
    items: list[TransactionResponse]
