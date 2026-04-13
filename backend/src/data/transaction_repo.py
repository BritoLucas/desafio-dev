from __future__ import annotations

from decimal import Decimal

from sqlalchemy import and_, distinct, func, insert, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from datetime import timezone

from src.core.entities.transaction import StoreSummary, Transaction, TransactionFilters, TransactionType
from src.core.interfaces.transaction_repo import TransactionRepository
from src.data.models import TransactionORM, TransactionTypeORM

_types_cache: dict[int, TransactionType] | None = None


class PostgresTransactionRepository(TransactionRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def find_all_types(self) -> list[TransactionType]:
        global _types_cache
        if _types_cache is not None:
            return list(_types_cache.values())
        result = await self._session.execute(select(TransactionTypeORM))
        types = [self._to_type_entity(orm) for orm in result.scalars().all()]
        _types_cache = {t.code: t for t in types}
        return types

    async def save_all(self, transactions: list[Transaction]) -> list[Transaction]:
        if not transactions:
            return transactions
        rows = [
            {
                "id": t.id,
                "type_code": t.type.code,
                "occurred_at": t.occurred_at,
                "amount": t.amount,
                "cpf": t.cpf,
                "card": t.card,
                "store_owner": t.store_owner,
                "store_name": t.store_name,
                "raw_hash": t.raw_hash or None,
            }
            for t in transactions
        ]
        await self._session.execute(insert(TransactionORM), rows)
        await self._session.commit()
        return transactions

    async def find_existing_hashes(self, hashes: set[str]) -> set[str]:
        if not hashes:
            return set()
        result = await self._session.execute(
            select(TransactionORM.raw_hash).where(
                and_(TransactionORM.raw_hash.isnot(None), TransactionORM.raw_hash.in_(hashes))
            )
        )
        return set(result.scalars().all())

    async def find_stores_paginated(
        self, page: int, page_size: int, search: str | None
    ) -> tuple[list[StoreSummary], int]:
        filters = []
        if search:
            filters.append(TransactionORM.store_name.ilike(f"%{search}%"))

        count_stmt = select(func.count(distinct(TransactionORM.store_name)))
        if filters:
            count_stmt = count_stmt.where(*filters)
        total: int = (await self._session.execute(count_stmt)).scalar_one()

        stmt = (
            select(
                TransactionORM.store_name,
                TransactionORM.store_owner,
                func.sum(TransactionORM.amount * TransactionTypeORM.sign).label("balance"),
            )
            .join(TransactionTypeORM, TransactionORM.type_code == TransactionTypeORM.code)
            .group_by(TransactionORM.store_name, TransactionORM.store_owner)
            .order_by(TransactionORM.store_name)
            .limit(page_size)
            .offset((page - 1) * page_size)
        )
        if filters:
            stmt = stmt.where(*filters)

        rows = (await self._session.execute(stmt)).all()
        return (
            [
                StoreSummary(
                    store_name=r.store_name,
                    store_owner=r.store_owner,
                    balance=Decimal(str(r.balance)),
                )
                for r in rows
            ],
            total,
        )

    async def find_transactions_by_store(
        self, store_name: str, page: int, page_size: int, filters: TransactionFilters
    ) -> tuple[list[Transaction], int]:
        from datetime import datetime, timedelta

        conditions = [TransactionORM.store_name == store_name]

        if filters.nature is not None:
            conditions.append(TransactionTypeORM.nature == filters.nature)
        if filters.type_code is not None:
            conditions.append(TransactionORM.type_code == filters.type_code)
        if filters.date_from is not None:
            dt_from = datetime(
                filters.date_from.year, filters.date_from.month, filters.date_from.day,
                tzinfo=timezone.utc,
            )
            conditions.append(TransactionORM.occurred_at >= dt_from)
        if filters.date_to is not None:
            dt_to = datetime(
                filters.date_to.year, filters.date_to.month, filters.date_to.day,
                tzinfo=timezone.utc,
            ) + timedelta(days=1)
            conditions.append(TransactionORM.occurred_at < dt_to)

        base = (
            select(TransactionORM)
            .join(TransactionTypeORM, TransactionORM.type_code == TransactionTypeORM.code)
            .where(*conditions)
        )

        count_stmt = select(func.count()).select_from(base.subquery())
        total: int = (await self._session.execute(count_stmt)).scalar_one()

        stmt = (
            base
            .options(selectinload(TransactionORM.type))
            .order_by(TransactionORM.occurred_at)
            .limit(page_size)
            .offset((page - 1) * page_size)
        )
        rows = (await self._session.execute(stmt)).scalars().all()
        return [self._to_entity(orm) for orm in rows], total

    def _to_type_entity(self, orm: TransactionTypeORM) -> TransactionType:
        return TransactionType(
            code=orm.code,
            description=orm.description,
            nature=orm.nature,
            sign=orm.sign,
        )

    def _to_entity(self, orm: TransactionORM) -> Transaction:
        return Transaction(
            id=orm.id,
            type=self._to_type_entity(orm.type),
            occurred_at=orm.occurred_at,
            amount=Decimal(str(orm.amount)),
            cpf=orm.cpf,
            card=orm.card,
            store_owner=orm.store_owner,
            store_name=orm.store_name,
            raw_hash=orm.raw_hash or "",
        )
