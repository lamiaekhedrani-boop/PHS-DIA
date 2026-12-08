from fastapi import APIRouter, Depends

from app.modules.users.schemas import Account
from .dependencies import current_user

router = APIRouter(prefix="/auth", tags=["Authentification"])


@router.get("/me", response_model=Account)
def me(account=Depends(current_user)):
    return account
