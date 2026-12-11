import asyncio
from contextlib import asynccontextmanager
import logging

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from .core.config import settings
from .core.database import engine
from .modules.auth.router import router as auth_router
from .modules.users.router import router as users_router
from .modules.patients.router import router as patients_router
from .modules.assignments.router import router as assignments_router
from .modules.records.router import router as records_router
from .modules.alerts.router import router as alerts_router
from .modules.ml.router import router as ml_router
from .modules.audit.collector import run_collection
from .modules.audit.router import router as audit_router

logger = logging.getLogger(__name__)


async def collect_periodically():
    while True:
        try:
            await asyncio.to_thread(run_collection)
        except Exception as exc:
            logger.warning("Collecte Keycloak indisponible (%s).", type(exc).__name__)
        await asyncio.sleep(60)


@asynccontextmanager
async def lifespan(_app):
    task = asyncio.create_task(collect_periodically())
    try:
        yield
    finally:
        task.cancel()
        await asyncio.gather(task, return_exceptions=True)


app = FastAPI(lifespan=lifespan, title="PHS-DIA", docs_url=None, redoc_url=None, openapi_url="/api/openapi.json")
app.include_router(auth_router, prefix="/api")
app.include_router(users_router, prefix="/api")
app.include_router(patients_router, prefix="/api")
app.include_router(assignments_router, prefix="/api")
app.include_router(records_router, prefix="/api")
app.include_router(audit_router, prefix="/api")
app.include_router(alerts_router, prefix="/api")
app.include_router(ml_router, prefix="/api")


@app.middleware("http")
async def prevent_api_caching(request, call_next):
    response = await call_next(request)
    if request.url.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
    return response


@app.exception_handler(RequestValidationError)
async def invalid_input(_request, _error):
    return JSONResponse({"detail": "Vérifiez les champs du formulaire."}, status_code=422)


@app.get("/health")
def health():
    try:
        with engine().connect() as db:
            db.execute(text("SELECT 1"))
        response = httpx.get(f"{settings().internal_realm}/protocol/openid-connect/certs", timeout=3)
        response.raise_for_status()
        if not response.json().get("keys"):
            raise ValueError("Aucune clé de signature")
    except (SQLAlchemyError, httpx.HTTPError, ValueError) as exc:
        raise HTTPException(503, "Service indisponible.") from exc
    return {"status": "ok"}
