from typing import Annotated

import httpx
from fastapi import Depends, HTTPException, Request
from jose import JWTError, jwt
from sqlalchemy.ext.asyncio import AsyncSession

from src import settings
from src.core.interfaces.transaction_repo import TransactionRepository
from src.core.interfaces.user_repo import UserRepository
from src.core.services.auth_service import AuthService
from src.core.services.cnab_import_service import CnabImportService
from src.core.services.list_store_transactions_service import ListStoreTransactionsService
from src.core.services.list_stores_service import ListStoresService
from src.data.transaction_repo import PostgresTransactionRepository
from src.data.user_repo import PostgresUserRepository
from src.infra.database import get_session


async def require_auth(request: Request) -> str:
    authorization = request.headers.get("Authorization", "")
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid token")
    token = authorization[7:]
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=["HS256"])
        return payload["user_id"]
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")


def get_transaction_repo(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> TransactionRepository:
    return PostgresTransactionRepository(session)


def get_user_repo(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> UserRepository:
    return PostgresUserRepository(session)


def get_cnab_import_service(
    repo: Annotated[TransactionRepository, Depends(get_transaction_repo)],
) -> CnabImportService:
    return CnabImportService(transaction_repo=repo)


def get_list_stores_service(
    repo: Annotated[TransactionRepository, Depends(get_transaction_repo)],
) -> ListStoresService:
    return ListStoresService(transaction_repo=repo)


def get_list_store_transactions_service(
    repo: Annotated[TransactionRepository, Depends(get_transaction_repo)],
) -> ListStoreTransactionsService:
    return ListStoreTransactionsService(transaction_repo=repo)


def get_auth_service(
    repo: Annotated[UserRepository, Depends(get_user_repo)],
) -> AuthService:
    return AuthService(
        user_repo=repo,
        http_client=httpx.AsyncClient(),
        github_client_id=settings.GITHUB_CLIENT_ID,
        github_client_secret=settings.GITHUB_CLIENT_SECRET,
        jwt_secret=settings.JWT_SECRET,
        jwt_expire_hours=settings.JWT_EXPIRE_HOURS,
    )
