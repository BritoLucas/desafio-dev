from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel


class TransactionTypeResponse(BaseModel):
    code: int
    description: str
    nature: str


class TransactionResponse(BaseModel):
    id: UUID
    type: TransactionTypeResponse
    occurred_at: datetime
    amount: Decimal
    cpf: str
    card: str
    store_owner: str
    store_name: str


class LineErrorResponse(BaseModel):
    line: int
    content: str
    error: str


class UploadResponse(BaseModel):
    imported: int
    errors: list[LineErrorResponse]
    duplicates: list[LineErrorResponse]
    transactions: list[TransactionResponse]
