from __future__ import annotations

import hashlib
from dataclasses import dataclass
from datetime import datetime, timezone, timedelta
from decimal import Decimal
from uuid import uuid4

from src.core.entities.transaction import ParseLineError, ParseResult, Transaction, TransactionType
from src.core.exceptions import InvalidTransactionTypeError

UTC_MINUS_3 = timezone(timedelta(hours=-3))


@dataclass
class CnabParserService:
    transaction_types: dict[int, TransactionType]

    def handle(self, raw_content: bytes) -> ParseResult:
        lines = raw_content.decode("utf-8").splitlines()
        transactions: list[Transaction] = []
        transaction_lines: list[tuple[int, str]] = []
        errors: list[ParseLineError] = []
        for line_number, line in enumerate(lines, start=1):
            if not line.strip():
                continue
            try:
                transactions.append(self._parse_line(line))
                transaction_lines.append((line_number, line))
            except Exception as exc:
                errors.append(ParseLineError(line_number=line_number, line=line, error=str(exc)))
        return ParseResult(transactions=transactions, transaction_lines=transaction_lines, errors=errors)

    def _parse_line(self, line: str) -> Transaction:
        type_code = int(line[0])
        if type_code not in self.transaction_types:
            raise InvalidTransactionTypeError(f"Unknown transaction type: {type_code}")

        return Transaction(
            id=uuid4(),
            type=self.transaction_types[type_code],
            occurred_at=self._parse_datetime(line[1:9], line[42:48]),
            amount=self._parse_amount(line[9:19]),
            cpf=line[19:30].strip(),
            card=line[30:42].strip(),
            store_owner=line[48:62].strip(),
            store_name=line[62:81].strip(),
            raw_hash=hashlib.sha256(line.encode()).hexdigest(),
        )

    def _parse_amount(self, raw: str) -> Decimal:
        return Decimal(raw) / Decimal("100")

    def _parse_datetime(self, date_str: str, time_str: str) -> datetime:
        dt = datetime(
            int(date_str[0:4]),
            int(date_str[4:6]),
            int(date_str[6:8]),
            int(time_str[0:2]),
            int(time_str[2:4]),
            int(time_str[4:6]),
            tzinfo=UTC_MINUS_3,
        )
        return dt.astimezone(timezone.utc)
