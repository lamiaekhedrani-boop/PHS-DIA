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

app = FastAPI(title="PHS-DIA", docs_url=None, redoc_url=None, openapi_url="/api/openapi.json")
app.include_router(auth_router, prefix="/api")
app.include_router(users_router, prefix="/api")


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
