from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from uuid import UUID


@dataclass
class TransactionType:
    code: int
    description: str
    nature: str   # "entrada" | "saida"
    sign: int     # +1 | -1


@dataclass
class Transaction:
    id: UUID
    type: TransactionType
    occurred_at: datetime   # UTC
    amount: Decimal
    cpf: str
    card: str
    store_owner: str
    store_name: str
    raw_hash: str = ""      # SHA-256 da linha original (para dedup)


@dataclass
class StoreSummary:
    store_name: str
    store_owner: str
    balance: Decimal


@dataclass
class PaginatedStoreSummary:
    page: int
    page_size: int
    total: int
    items: list[StoreSummary]


@dataclass
class TransactionFilters:
    nature: str | None = None       # "entrada" | "saida"
    type_code: int | None = None
    date_from: date | None = None
    date_to: date | None = None


@dataclass
class PaginatedTransactions:
    page: int
    page_size: int
    total: int
    items: list[Transaction]


@dataclass
class ParseLineError:
    line_number: int
    line: str
    error: str


@dataclass
class ParseResult:
    transactions: list[Transaction]
    transaction_lines: list[tuple[int, str]]  # paralelo a transactions
    errors: list[ParseLineError]


@dataclass
class ImportResult:
    transactions: list[Transaction]
    errors: list[ParseLineError]
    duplicates: list[ParseLineError]
