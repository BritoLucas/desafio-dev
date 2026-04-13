from unittest.mock import AsyncMock

import pytest

from src.core.entities.transaction import ImportResult, Transaction, TransactionType
from src.core.interfaces.transaction_repo import TransactionRepository
from src.core.services.cnab_import_service import CnabImportService

TYPES = {
    3: TransactionType(code=3, description="Financiamento", nature="saida", sign=-1),
    5: TransactionType(code=5, description="Recebimento Empréstimo", nature="entrada", sign=1),
}

CNAB_CONTENT = (
    b"3201903010000014200096206760174753****3153153453JOAO MACEDO   BAR DO JOAO       \n"
    b"5201903010000013200556418150633123****7687145607MARIA JOSEFINALOJA DO O - MATRIZ\n"
)


@pytest.fixture
def mock_repo():
    repo = AsyncMock(spec=TransactionRepository)
    repo.find_all_types.return_value = list(TYPES.values())
    repo.save_all.side_effect = lambda txns: txns
    repo.find_existing_hashes.return_value = set()
    return repo


@pytest.fixture
def service(mock_repo):
    return CnabImportService(transaction_repo=mock_repo)


async def test_imports_all_lines(service, mock_repo):
    """
    Dado que um conteúdo CNAB com 2 linhas válidas é fornecido,
    quando handle() for chamado,
    então deve retornar um ImportResult com 2 transações, sem erros e sem duplicatas.
    """
    result = await service.handle(CNAB_CONTENT)

    assert isinstance(result, ImportResult)
    assert len(result.transactions) == 2
    assert result.errors == []
    assert result.duplicates == []
    mock_repo.save_all.assert_called_once()
    saved = mock_repo.save_all.call_args[0][0]
    assert len(saved) == 2


async def test_loads_transaction_types_from_repo(service, mock_repo):
    """
    Dado que o repositório possui tipos de transação cadastrados,
    quando handle() for chamado,
    então deve consultar os tipos via find_all_types antes de parsear.
    """
    await service.handle(CNAB_CONTENT)

    mock_repo.find_all_types.assert_called_once()


async def test_returns_transactions_with_correct_type(service, mock_repo):
    """
    Dado que a primeira linha do CNAB é do tipo 3 (Financiamento),
    quando handle() for chamado,
    então a primeira transação em ImportResult.transactions deve ter type.code=3 e nature='saida'.
    """
    result = await service.handle(CNAB_CONTENT)

    assert result.transactions[0].type.code == 3
    assert result.transactions[0].type.nature == "saida"


CNAB_MIXED = (
    b"3201903010000014200096206760174753****3153153453JOAO MACEDO   BAR DO JOAO       \n"
    b"0201903010000014200096206760174753****3153153453JOAO MACEDO   BAR DO JOAO       \n"
    b"5201903010000013200556418150633123****7687145607MARIA JOSEFINALOJA DO O - MATRIZ\n"
)


async def test_handle_returns_errors_for_invalid_lines(service, mock_repo):
    """
    Dado que um conteúdo CNAB contém 2 linhas válidas e 1 linha inválida,
    quando handle() for chamado,
    então deve retornar um ImportResult com 2 transações, 1 erro e 0 duplicatas.
    """
    result = await service.handle(CNAB_MIXED)

    assert len(result.transactions) == 2
    assert len(result.errors) == 1
    assert result.errors[0].line_number == 2
    assert result.duplicates == []


async def test_handle_detects_duplicate_transactions(service, mock_repo):
    """
    Dado que o repositório já possui o hash de uma das linhas do arquivo,
    quando handle() for chamado,
    então deve importar apenas as linhas novas e reportar a duplicata com seu número de linha.
    """
    import hashlib
    first_line = b"3201903010000014200096206760174753****3153153453JOAO MACEDO   BAR DO JOAO       "
    existing_hash = hashlib.sha256(first_line).hexdigest()
    mock_repo.find_existing_hashes.return_value = {existing_hash}

    result = await service.handle(CNAB_CONTENT)

    assert len(result.transactions) == 1
    assert len(result.duplicates) == 1
    assert result.duplicates[0].line_number == 1
    assert "já importada" in result.duplicates[0].error
