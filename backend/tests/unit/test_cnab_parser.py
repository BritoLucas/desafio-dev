from datetime import datetime, timezone, timedelta
from decimal import Decimal
from uuid import UUID

import pytest

from src.core.entities.transaction import ParseLineError, Transaction, TransactionType
from src.core.exceptions import InvalidTransactionTypeError
from src.core.services.cnab_parser_service import CnabParserService

UTC_MINUS_3 = timezone(timedelta(hours=-3))

TRANSACTION_TYPES = {
    1: TransactionType(code=1, description="Débito", nature="entrada", sign=1),
    2: TransactionType(code=2, description="Boleto", nature="saida", sign=-1),
    3: TransactionType(code=3, description="Financiamento", nature="saida", sign=-1),
    4: TransactionType(code=4, description="Crédito", nature="entrada", sign=1),
    5: TransactionType(code=5, description="Recebimento Empréstimo", nature="entrada", sign=1),
    6: TransactionType(code=6, description="Vendas", nature="entrada", sign=1),
    7: TransactionType(code=7, description="Recebimento TED", nature="entrada", sign=1),
    8: TransactionType(code=8, description="Recebimento DOC", nature="entrada", sign=1),
    9: TransactionType(code=9, description="Aluguel", nature="saida", sign=-1),
}


@pytest.fixture
def parser():
    return CnabParserService(transaction_types=TRANSACTION_TYPES)


def test_parse_debit_transaction(parser):
    """
    Dado que uma linha CNAB válida do tipo 3 (Financiamento) é fornecida,
    quando o parser processar a linha,
    então deve retornar uma Transaction com nature='saida', sign=-1
    e todos os campos extraídos corretamente.
    """
    line = "3201903010000014200096206760174753****3153153453JOÃO MACEDO   BAR DO JOÃO       "
    result = parser._parse_line(line)

    assert isinstance(result, Transaction)
    assert isinstance(result.id, UUID)
    assert result.type.code == 3
    assert result.type.nature == "saida"
    assert result.type.sign == -1
    assert result.cpf == "09620676017"
    assert result.card == "4753****3153"
    assert result.store_owner == "JOÃO MACEDO"
    assert result.store_name == "BAR DO JOÃO"


def test_parse_amount_normalization(parser):
    """
    Dado que o campo valor contém '0000014200' (representando 142.00),
    quando o parser normalizar o valor,
    então deve retornar Decimal('142.00').
    """
    result = parser._parse_amount("0000014200")
    assert result == Decimal("142.00")


def test_parse_amount_small_value(parser):
    """
    Dado que o campo valor contém '0000000100' (representando 1.00),
    quando o parser normalizar o valor,
    então deve retornar Decimal('1.00').
    """
    result = parser._parse_amount("0000000100")
    assert result == Decimal("1.00")


def test_parse_datetime_utc_offset(parser):
    """
    Dado que data='20190301' e hora='153453' com fuso UTC-3,
    quando o parser combinar data e hora,
    então deve retornar datetime UTC equivalente a 2019-03-01T18:34:53Z.
    """
    result = parser._parse_datetime("20190301", "153453")
    expected = datetime(2019, 3, 1, 18, 34, 53, tzinfo=timezone.utc)
    assert result == expected


def test_parse_full_file(parser):
    """
    Dado que o conteúdo do arquivo CNAB.txt com 3 linhas válidas é fornecido,
    quando o parser processar o conteúdo completo,
    então deve retornar um ParseResult com 3 transações e nenhum erro.
    """
    content = (
        b"3201903010000014200096206760174753****3153153453JO\xc3\x83O MACEDO   BAR DO JO\xc3\x83O       \n"
        b"5201903010000013200556418150633123****7687145607MARIA JOSEFINALOJA DO O - MATRIZ\n"
        b"3201903010000012200845152540736777****1313172712MARCOS PEREIRAMERCADO DA AVENIDA\n"
    )
    result = parser.handle(content)
    assert len(result.transactions) == 3
    assert all(isinstance(t, Transaction) for t in result.transactions)
    assert result.errors == []


def test_parse_invalid_type_raises(parser):
    """
    Dado que uma linha CNAB contém um tipo de transação inválido (código 0),
    quando _parse_line() processar a linha diretamente,
    então deve lançar InvalidTransactionTypeError.
    """
    line = "0201903010000014200096206760174753****3153153453JOÃO MACEDO   BAR DO JOÃO       "
    with pytest.raises(InvalidTransactionTypeError):
        parser._parse_line(line)


def test_handle_collects_errors_without_stopping(parser):
    """
    Dado que um conteúdo CNAB contém linhas válidas e inválidas intercaladas,
    quando handle() processar o conteúdo,
    então deve retornar as transações válidas e registrar os erros por número de linha,
    sem interromper o processamento.
    """
    content = (
        b"3201903010000014200096206760174753****3153153453JOAO MACEDO   BAR DO JOAO       \n"
        b"0201903010000014200096206760174753****3153153453JOAO MACEDO   BAR DO JOAO       \n"
        b"5201903010000013200556418150633123****7687145607MARIA JOSEFINALOJA DO O - MATRIZ\n"
    )
    result = parser.handle(content)

    assert len(result.transactions) == 2
    assert len(result.errors) == 1
    assert result.errors[0].line_number == 2
    assert isinstance(result.errors[0], ParseLineError)
    assert "0" in result.errors[0].error or "Unknown" in result.errors[0].error


def test_skips_empty_lines(parser):
    """
    Dado que o conteúdo CNAB contém linhas vazias entre as transações,
    quando o parser processar o conteúdo,
    então deve ignorar as linhas vazias e retornar apenas as transações válidas sem erros.
    """
    content = (
        b"3201903010000014200096206760174753****3153153453JOAO MACEDO   BAR DO JOAO       \n"
        b"\n"
        b"5201903010000013200556418150633123****7687145607MARIA JOSEFINALOJA DO O - MATRIZ\n"
    )
    result = parser.handle(content)
    assert len(result.transactions) == 2
    assert result.errors == []
