from fastapi import APIRouter

from src.api.v1.controllers import auth, cnab, stores

router = APIRouter(prefix="/api/v1")
router.include_router(auth.router)
router.include_router(cnab.router)
router.include_router(stores.router)
