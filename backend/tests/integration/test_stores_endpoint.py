import io

import pytest

pytestmark = pytest.mark.asyncio(loop_scope="session")

CNAB_FULL = (
    b"3201903010000014200096206760174753****3153153453JOAO MACEDO   BAR DO JOAO       \n"
    b"5201903010000013200556418150633123****7687145607MARIA JOSEFINALOJA DO O - MATRIZ\n"
    b"4201903010000015232556418150631234****6678100000MARIA JOSEFINALOJA DO O - FILIAL\n"
    b"1201903010000011200096206760173648****0099150000JOAO MACEDO   BAR DO JOAO       \n"
)


async def _upload(client, auth_headers, content: bytes) -> None:
    await client.post(
        "/api/v1/cnab/upload",
        files={"file": ("CNAB.txt", io.BytesIO(content), "text/plain")},
        headers=auth_headers,
    )


async def test_list_stores_groups_by_store(client, auth_headers):
    """
    Dado que transações de 3 lojas distintas foram importadas,
    quando GET /api/v1/stores for chamado,
    então deve retornar 3 lojas com saldo calculado, sem transações embutidas.
    """
    await _upload(client, auth_headers, CNAB_FULL)

    response = await client.get("/api/v1/stores", headers=auth_headers)

    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 3
    store_names = {s["store_name"] for s in data["items"]}
    assert "BAR DO JOAO" in store_names
    assert "LOJA DO O - MATRIZ" in store_names
    assert "transactions" not in data["items"][0]


async def test_list_stores_pagination(client, auth_headers):
    """
    Dado que existem 3 lojas e page_size=2,
    quando GET /api/v1/stores?page=1&page_size=2 for chamado,
    então deve retornar 2 itens com total=3.
    """
    await _upload(client, auth_headers, CNAB_FULL)

    response = await client.get("/api/v1/stores?page=1&page_size=2", headers=auth_headers)

    data = response.json()
    assert data["total"] == 3
    assert len(data["items"]) == 2
    assert data["page"] == 1
    assert data["page_size"] == 2


async def test_list_stores_search_by_name(client, auth_headers):
    """
    Dado que existem 3 lojas importadas,
    quando GET /api/v1/stores?search=JOAO for chamado,
    então deve retornar apenas as lojas cujo nome contém 'JOAO'.
    """
    await _upload(client, auth_headers, CNAB_FULL)

    response = await client.get("/api/v1/stores?search=JOAO", headers=auth_headers)

    data = response.json()
    assert data["total"] == 1
    assert data["items"][0]["store_name"] == "BAR DO JOAO"


async def test_list_stores_requires_auth(client):
    """
    Dado que uma requisição sem token JWT é feita,
    quando GET /api/v1/stores for chamado,
    então deve retornar status 401.
    """
    response = await client.get("/api/v1/stores")

    assert response.status_code == 401


async def test_list_store_transactions_paginated(client, auth_headers):
    """
    Dado que transações de 'BAR DO JOAO' foram importadas,
    quando GET /api/v1/stores/BAR DO JOAO/transactions for chamado sem filtros,
    então deve retornar as transações paginadas daquela loja.
    """
    await _upload(client, auth_headers, CNAB_FULL)

    response = await client.get(
        "/api/v1/stores/BAR DO JOAO/transactions?page=1&page_size=25",
        headers=auth_headers,
    )

    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 2
    assert len(data["items"]) == 2
    assert all(t["store_name"] == "BAR DO JOAO" for t in data["items"])


async def test_list_store_transactions_filter_by_nature(client, auth_headers):
    """
    Dado que 'BAR DO JOAO' tem 1 transação de entrada e 1 de saída,
    quando GET .../transactions?nature=saida for chamado,
    então deve retornar apenas a transação de saída.
    """
    await _upload(client, auth_headers, CNAB_FULL)

    response = await client.get(
        "/api/v1/stores/BAR DO JOAO/transactions?nature=saida",
        headers=auth_headers,
    )

    data = response.json()
    assert data["total"] == 1
    assert data["items"][0]["type"]["nature"] == "saida"


async def test_list_store_transactions_filter_by_type_code(client, auth_headers):
    """
    Dado que 'BAR DO JOAO' tem transações dos tipos 3 e 2,
    quando GET .../transactions?type_code=3 for chamado,
    então deve retornar apenas transações do tipo 3.
    """
    await _upload(client, auth_headers, CNAB_FULL)

    response = await client.get(
        "/api/v1/stores/BAR DO JOAO/transactions?type_code=3",
        headers=auth_headers,
    )

    data = response.json()
    assert data["total"] == 1
    assert data["items"][0]["type"]["code"] == 3


async def test_list_store_transactions_filter_by_date_range(client, auth_headers):
    """
    Dado que 'BAR DO JOAO' tem transações em 2019-03-01,
    quando GET .../transactions?date_from=2019-03-01&date_to=2019-03-01 for chamado,
    então deve retornar as transações do dia.
    """
    await _upload(client, auth_headers, CNAB_FULL)

    response = await client.get(
        "/api/v1/stores/BAR DO JOAO/transactions?date_from=2019-03-01&date_to=2019-03-01",
        headers=auth_headers,
    )

    data = response.json()
    assert data["total"] == 2


async def test_list_store_transactions_filter_out_of_range(client, auth_headers):
    """
    Dado que 'BAR DO JOAO' tem transações em 2019-03-01,
    quando GET .../transactions?date_from=2020-01-01 for chamado,
    então deve retornar 0 transações.
    """
    await _upload(client, auth_headers, CNAB_FULL)

    response = await client.get(
        "/api/v1/stores/BAR DO JOAO/transactions?date_from=2020-01-01",
        headers=auth_headers,
    )

    data = response.json()
    assert data["total"] == 0


async def test_list_store_transactions_requires_auth(client):
    """
    Dado que uma requisição sem token JWT é feita,
    quando GET /api/v1/stores/{store_name}/transactions for chamado,
    então deve retornar status 401.
    """
    response = await client.get("/api/v1/stores/BAR DO JOAO/transactions")

    assert response.status_code == 401
