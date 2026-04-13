from __future__ import annotations

from dataclasses import dataclass

from src.core.entities.transaction import ImportResult, ParseLineError
from src.core.interfaces.transaction_repo import TransactionRepository
from src.core.services.cnab_parser_service import CnabParserService


@dataclass
class CnabImportService:
    transaction_repo: TransactionRepository

    async def handle(self, file_content: bytes) -> ImportResult:
        types = await self.transaction_repo.find_all_types()
        types_by_code = {t.code: t for t in types}
        parser = CnabParserService(transaction_types=types_by_code)
        parsed = parser.handle(file_content)

        hashes = {t.raw_hash for t in parsed.transactions}
        existing = await self.transaction_repo.find_existing_hashes(hashes)

        to_save = []
        duplicates: list[ParseLineError] = []
        for tx, (line_number, raw_line) in zip(parsed.transactions, parsed.transaction_lines):
            if tx.raw_hash in existing:
                duplicates.append(ParseLineError(
                    line_number=line_number,
                    line=raw_line,
                    error="Transação já importada anteriormente",
                ))
            else:
                to_save.append(tx)

        saved = await self.transaction_repo.save_all(to_save)
        return ImportResult(transactions=saved, errors=parsed.errors, duplicates=duplicates)
