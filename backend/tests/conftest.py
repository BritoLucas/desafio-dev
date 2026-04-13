from datetime import datetime, timedelta, timezone

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from jose import jwt
from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from src import settings
from src.api.main import app
from src.infra.database import Base, get_session

# Use a separate test database (same host, different db name)
_base_url = settings.DATABASE_URL.rsplit("/", 1)[0]
TEST_DATABASE_URL = f"{_base_url}/cnab_test_db"

test_engine = create_async_engine(TEST_DATABASE_URL, echo=False)
TestAsyncSession = async_sessionmaker(test_engine, expire_on_commit=False)


@pytest_asyncio.fixture(scope="session")
async def setup_database():
    admin_url = f"{_base_url}/postgres"
    admin_engine = create_async_engine(admin_url, isolation_level="AUTOCOMMIT")
    async with admin_engine.connect() as conn:
        exists = await conn.scalar(
            text("SELECT 1 FROM pg_database WHERE datname = 'cnab_test_db'")
        )
        if not exists:
            await conn.execute(text("CREATE DATABASE cnab_test_db"))
    await admin_engine.dispose()

    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
        await conn.execute(
            text("""
                INSERT INTO transaction_types
                    (code, description, nature, sign) VALUES
                (1, 'Débito', 'entrada', 1),
                (2, 'Boleto', 'saida', -1),
                (3, 'Financiamento', 'saida', -1),
                (4, 'Crédito', 'entrada', 1),
                (5, 'Recebimento Empréstimo', 'entrada', 1),
                (6, 'Vendas', 'entrada', 1),
                (7, 'Recebimento TED', 'entrada', 1),
                (8, 'Recebimento DOC', 'entrada', 1),
                (9, 'Aluguel', 'saida', -1)
            """)
        )
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def db_session(setup_database) -> AsyncSession:
    async with TestAsyncSession() as session:
        yield session
    async with TestAsyncSession() as cleanup:
        await cleanup.execute(
            text("TRUNCATE transactions, users RESTART IDENTITY CASCADE")
        )
        await cleanup.commit()


def create_test_token(
    user_id: str = "00000000-0000-0000-0000-000000000001",
) -> str:
    payload = {
        "user_id": user_id,
        "exp": datetime.now(timezone.utc) + timedelta(hours=1),
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm="HS256")


@pytest_asyncio.fixture
async def client(db_session: AsyncSession) -> AsyncClient:
    app.dependency_overrides[get_session] = lambda: db_session
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def auth_headers() -> dict:
    token = create_test_token()
    return {"Authorization": f"Bearer {token}"}
