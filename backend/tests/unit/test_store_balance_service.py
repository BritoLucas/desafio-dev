from decimal import Decimal
from unittest.mock import AsyncMock

import pytest

from src.core.entities.transaction import (
    PaginatedStoreSummary,
    PaginatedTransactions,
    StoreSummary,
    Transaction,
    TransactionFilters,
    TransactionType,
)
from src.core.interfaces.transaction_repo import TransactionRepository
from src.core.services.list_store_transactions_service import ListStoreTransactionsService
from src.core.services.list_stores_service import ListStoresService

DEBIT = TransactionType(code=1, description="Débito", nature="entrada", sign=1)


@pytest.fixture
def mock_repo():
    return AsyncMock(spec=TransactionRepository)


# ---------------------------------------------------------------------------
# ListStoresService
# ---------------------------------------------------------------------------

@pytest.fixture
def list_stores_service(mock_repo):
    return ListStoresService(transaction_repo=mock_repo)


async def test_list_stores_returns_paginated_summary(list_stores_service, mock_repo):
    """
    Dado que o repositório retorna 2 lojas com saldo calculado,
    quando ListStoresService.handle() for chamado,
    então deve retornar PaginatedStoreSummary com os dados corretos.
    """
    mock_repo.find_stores_paginated.return_value = (
        [
            StoreSummary("BAR DO JOÃO", "JOÃO MACEDO", Decimal("32.00")),
            StoreSummary("MERCADO TOP", "PEDRO LIMA", Decimal("500.00")),
        ],
        2,
    )

    result = await list_stores_service.handle(page=1, page_size=10, search=None)

    assert isinstance(result, PaginatedStoreSummary)
    assert result.total == 2
    assert len(result.items) == 2
    mock_repo.find_stores_paginated.assert_called_once_with(1, 10, None)


async def test_list_stores_passes_search_to_repo(list_stores_service, mock_repo):
    """
    Dado que um termo de busca é fornecido,
    quando handle() for chamado com search='bar',
    então deve repassar o parâmetro ao repositório.
    """
    mock_repo.find_stores_paginated.return_value = ([], 0)

    await list_stores_service.handle(page=1, page_size=10, search="bar")

    mock_repo.find_stores_paginated.assert_called_once_with(1, 10, "bar")


# ---------------------------------------------------------------------------
# ListStoreTransactionsService
# ---------------------------------------------------------------------------

@pytest.fixture
def list_txns_service(mock_repo):
    return ListStoreTransactionsService(transaction_repo=mock_repo)


async def test_list_store_transactions_returns_paginated(list_txns_service, mock_repo):
    """
    Dado que o repositório retorna 1 transação para a loja solicitada,
    quando ListStoreTransactionsService.handle() for chamado sem filtros,
    então deve retornar PaginatedTransactions com 1 item e repassar TransactionFilters vazio.
    """
    from datetime import datetime, timezone
    from uuid import uuid4

    tx = Transaction(
        id=uuid4(),
        type=DEBIT,
        occurred_at=datetime(2019, 3, 1, 15, 0, 0, tzinfo=timezone.utc),
        amount=Decimal("142.00"),
        cpf="09620676017",
        card="4753****3153",
        store_owner="JOÃO MACEDO",
        store_name="BAR DO JOÃO",
    )
    mock_repo.find_transactions_by_store.return_value = ([tx], 1)
    filters = TransactionFilters()

    result = await list_txns_service.handle("BAR DO JOÃO", page=1, page_size=25, filters=filters)

    assert isinstance(result, PaginatedTransactions)
    assert result.total == 1
    assert len(result.items) == 1
    mock_repo.find_transactions_by_store.assert_called_once_with("BAR DO JOÃO", 1, 25, filters)


async def test_list_store_transactions_passes_filters(list_txns_service, mock_repo):
    """
    Dado que filtros de natureza e período são fornecidos,
    quando handle() for chamado,
    então deve repassar TransactionFilters ao repositório sem alteração.
    """
    from datetime import date

    mock_repo.find_transactions_by_store.return_value = ([], 0)
    filters = TransactionFilters(nature="entrada", date_from=date(2023, 10, 15))

    await list_txns_service.handle("BAR DO JOÃO", page=1, page_size=25, filters=filters)

    mock_repo.find_transactions_by_store.assert_called_once_with("BAR DO JOÃO", 1, 25, filters)


async def test_list_store_transactions_empty_store(list_txns_service, mock_repo):
    """
    Dado que a loja não possui transações,
    quando handle() for chamado,
    então deve retornar PaginatedTransactions com total=0 e items=[].
    """
    mock_repo.find_transactions_by_store.return_value = ([], 0)

    result = await list_txns_service.handle("LOJA VAZIA", page=1, page_size=25, filters=TransactionFilters())

    assert result.total == 0
    assert result.items == []
