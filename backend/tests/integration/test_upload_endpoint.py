import io

import pytest
from sqlalchemy import text

pytestmark = pytest.mark.asyncio(loop_scope="session")

CNAB_CONTENT = (
    b"3201903010000014200096206760174753****3153153453JOAO MACEDO   BAR DO JOAO       \n"
    b"5201903010000013200556418150633123****7687145607MARIA JOSEFINALOJA DO O - MATRIZ\n"
    b"3201903010000012200845152540736777****1313172712MARCOS PEREIRAMERCADO DA AVENIDA\n"
)


async def test_upload_cnab_returns_imported_count(client, auth_headers):
    """
    Dado que um usuário autenticado envia um arquivo CNAB com 3 linhas válidas,
    quando a requisição POST /api/v1/cnab/upload for processada,
    então deve retornar status 200 com imported=3, lista de transações e errors=[].
    """
    response = await client.post(
        "/api/v1/cnab/upload",
        files={"file": ("CNAB.txt", io.BytesIO(CNAB_CONTENT), "text/plain")},
        headers=auth_headers,
    )

    assert response.status_code == 200
    data = response.json()
    assert data["imported"] == 3
    assert len(data["transactions"]) == 3
    assert data["errors"] == []
    assert data["duplicates"] == []


async def test_upload_requires_authentication(client):
    """
    Dado que uma requisição de upload é feita sem token JWT,
    quando POST /api/v1/cnab/upload for chamado,
    então deve retornar status 401.
    """
    response = await client.post(
        "/api/v1/cnab/upload",
        files={"file": ("CNAB.txt", io.BytesIO(CNAB_CONTENT), "text/plain")},
    )

    assert response.status_code == 401


async def test_upload_persists_transactions(client, auth_headers, db_session):
    """
    Dado que um arquivo CNAB válido é enviado,
    quando o upload for processado com sucesso,
    então as transações devem ser persistidas no banco de dados.
    """
    await client.post(
        "/api/v1/cnab/upload",
        files={"file": ("CNAB.txt", io.BytesIO(CNAB_CONTENT), "text/plain")},
        headers=auth_headers,
    )

    result = await db_session.execute(text("SELECT COUNT(*) FROM transactions"))
    count = result.scalar()
    assert count == 3


async def test_upload_with_invalid_lines_returns_errors(client, auth_headers):
    """
    Dado que um arquivo CNAB contém linhas válidas e inválidas intercaladas,
    quando POST /api/v1/cnab/upload for chamado,
    então deve retornar status 200 importando as linhas válidas e listando os erros
    com o número de linha, conteúdo e descrição do erro.
    """
    mixed_content = (
        b"3201903010000014200096206760174753****3153153453JOAO MACEDO   BAR DO JOAO       \n"
        b"0201903010000014200096206760174753****3153153453JOAO MACEDO   BAR DO JOAO       \n"
        b"5201903010000013200556418150633123****7687145607MARIA JOSEFINALOJA DO O - MATRIZ\n"
    )

    response = await client.post(
        "/api/v1/cnab/upload",
        files={"file": ("mixed.txt", io.BytesIO(mixed_content), "text/plain")},
        headers=auth_headers,
    )

    assert response.status_code == 200
    data = response.json()
    assert data["imported"] == 2
    assert len(data["errors"]) == 1
    err = data["errors"][0]
    assert err["line"] == 2
    assert "error" in err
    assert "content" in err
