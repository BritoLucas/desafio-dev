from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src import settings
from src.api.v1.router import router

app = FastAPI(title="CNAB Importer API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}
