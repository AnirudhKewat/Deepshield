"""FastAPI entrypoint for DeepShield."""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.config import settings
from app.database.connection import init_db
from app.api.cases import router as cases_router
from app.api.evidence import router as evidence_router
from app.api.analysis import router as analysis_router


@asynccontextmanager
async def lifespan(_: FastAPI):
    settings.ensure_directories()
    init_db()
    yield


app = FastAPI(
    title="DeepShield Forensic API",
    description="Multimodal AI Digital Forensics & Deepfake Investigation Platform",
    version="1.1.0",
    lifespan=lifespan,
)

app.include_router(cases_router)
app.include_router(evidence_router)
app.include_router(analysis_router)


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "deepshield-api", "version": "1.1.0"}
