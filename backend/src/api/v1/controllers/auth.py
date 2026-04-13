from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import RedirectResponse

from src import settings
from src.api.dependencies import get_auth_service, require_auth
from src.api.v1.models.auth import UserResponse
from src.core.exceptions import AuthError
from src.core.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.get("/github/login")
async def github_login() -> RedirectResponse:
    url = (
        f"https://github.com/login/oauth/authorize"
        f"?client_id={settings.GITHUB_CLIENT_ID}"
        f"&scope=user:email"
    )
    return RedirectResponse(url=url)


@router.get("/github/callback")
async def github_callback(
    code: str,
    service: Annotated[AuthService, Depends(get_auth_service)],
) -> RedirectResponse:
    try:
        token = await service.handle_github_callback(code)
    except AuthError as e:
        raise HTTPException(status_code=401, detail=str(e))
    return RedirectResponse(
        url=f"{settings.FRONTEND_URL}/auth/callback?token={token}"
    )


@router.get("/me", response_model=UserResponse)
async def me(user_id: Annotated[str, Depends(require_auth)]) -> UserResponse:
    return UserResponse(id=user_id, username="", email=None)
