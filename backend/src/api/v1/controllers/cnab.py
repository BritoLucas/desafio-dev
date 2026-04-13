from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, UploadFile

from src.api.dependencies import get_cnab_import_service, require_auth
from src.api.v1.models.cnab import (
    LineErrorResponse,
    TransactionResponse,
    TransactionTypeResponse,
    UploadResponse,
)
from src.core.services.cnab_import_service import CnabImportService

router = APIRouter(prefix="/cnab", tags=["cnab"])


@router.post("/upload", response_model=UploadResponse)
async def upload_cnab(
    file: UploadFile,
    _: Annotated[str, Depends(require_auth)],
    service: Annotated[CnabImportService, Depends(get_cnab_import_service)],
) -> UploadResponse:
    content = await file.read()
    result = await service.handle(content)

    return UploadResponse(
        imported=len(result.transactions),
        errors=[
            LineErrorResponse(line=e.line_number, content=e.line, error=e.error)
            for e in result.errors
        ],
        duplicates=[
            LineErrorResponse(line=e.line_number, content=e.line, error=e.error)
            for e in result.duplicates
        ],
        transactions=[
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
            for t in result.transactions
        ],
    )
