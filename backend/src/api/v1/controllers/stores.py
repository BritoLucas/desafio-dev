from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends

from src.api.dependencies import (
    get_list_store_transactions_service,
    get_list_stores_service,
    require_auth,
)
from src.api.v1.models.cnab import TransactionResponse, TransactionTypeResponse
from src.api.v1.models.store import (
    PaginatedStoreSummaryResponse,
    PaginatedTransactionsResponse,
    StoreSummaryResponse,
)
from src.core.entities.transaction import TransactionFilters
from src.core.services.list_store_transactions_service import ListStoreTransactionsService
from src.core.services.list_stores_service import ListStoresService

router = APIRouter(prefix="/stores", tags=["stores"])


@router.get("", response_model=PaginatedStoreSummaryResponse)
async def list_stores(
    _: Annotated[str, Depends(require_auth)],
    service: Annotated[ListStoresService, Depends(get_list_stores_service)],
    page: int = 1,
    page_size: int = 10,
    search: str | None = None,
) -> PaginatedStoreSummaryResponse:
    result = await service.handle(page=page, page_size=page_size, search=search)
    return PaginatedStoreSummaryResponse(
        page=result.page,
        page_size=result.page_size,
        total=result.total,
        items=[
            StoreSummaryResponse(
                store_name=s.store_name,
                store_owner=s.store_owner,
                balance=s.balance,
            )
            for s in result.items
        ],
    )


@router.get("/{store_name}/transactions", response_model=PaginatedTransactionsResponse)
async def list_store_transactions(
    store_name: str,
    _: Annotated[str, Depends(require_auth)],
    service: Annotated[ListStoreTransactionsService, Depends(get_list_store_transactions_service)],
    page: int = 1,
    page_size: int = 25,
    nature: str | None = None,
    type_code: int | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
) -> PaginatedTransactionsResponse:
    filters = TransactionFilters(
        nature=nature,
        type_code=type_code,
        date_from=date_from,
        date_to=date_to,
    )
    result = await service.handle(store_name=store_name, page=page, page_size=page_size, filters=filters)
    return PaginatedTransactionsResponse(
        page=result.page,
        page_size=result.page_size,
        total=result.total,
        items=[
            TransactionResponse(
                id=t.id,
                type=TransactionTypeResponse(
                    code=t.type.code,
                    description=t.type.description,
                    nature=t.type.nature,
                ),
                occurred_at=t.occurred_at,
                amount=t.amount,
                cpf=t.cpf,
                card=t.card,
                store_owner=t.store_owner,
                store_name=t.store_name,
            )
            for t in result.items
        ],
    )
