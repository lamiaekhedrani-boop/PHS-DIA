from dataclasses import dataclass
from functools import cache
from uuid import UUID

import httpx
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from .config import settings
from .rbac import Role

bearer = HTTPBearer(auto_error=False)


@dataclass(frozen=True)
class Identity:
    subject: UUID
    role: Role


@cache
def jwks():
    return jwt.PyJWKClient(f"{settings().internal_realm}/protocol/openid-connect/certs", timeout=4)


@cache
def introspection_client():
    return httpx.Client(timeout=4)


def session_is_active(token: str) -> bool:
    config = settings()
    try:
        response = introspection_client().post(
            f"{config.internal_realm}/protocol/openid-connect/token/introspect",
            auth=(config.service_client, config.service_secret),
            data={"token": token, "token_type_hint": "access_token"},
        )
        response.raise_for_status()
        return response.json()["active"] is True
    except (httpx.HTTPError, ValueError, KeyError, TypeError) as exc:
        raise HTTPException(503, "Service d’identité indisponible.") from exc


def authenticate(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)) -> Identity:
    unauthorized = HTTPException(401, "Session absente, invalide ou expirée.", {"WWW-Authenticate": "Bearer"})
    if credentials is None:
        raise unauthorized
    config = settings()
    token = credentials.credentials
    try:
        header = jwt.get_unverified_header(token)
        if header.get("alg") != "RS256" or not isinstance(header.get("kid"), str):
            raise unauthorized
        claims = jwt.decode(
            token, jwks().get_signing_key_from_jwt(token).key, algorithms=["RS256"],
            issuer=config.issuer, audience=config.audience,
            options={"require": ["exp", "iat", "iss", "aud", "sub", "azp", "typ"]},
        )
        if claims["azp"] != config.frontend_client or claims["typ"] != "Bearer":
            raise unauthorized
        realm = claims.get("realm_access")
        roles = realm.get("roles") if isinstance(realm, dict) else None
        business_roles = set(Role).intersection(role for role in roles if isinstance(role, str)) if isinstance(roles, list) else set()
        timestamps = ("iat", "exp", "nbf") if "nbf" in claims else ("iat", "exp")
        if len(business_roles) != 1 or any(type(claims[name]) is not int for name in timestamps):
            raise unauthorized
        identity = Identity(UUID(claims["sub"]), Role(business_roles.pop()))
        if not session_is_active(token):
            raise unauthorized
        return identity
    except jwt.PyJWKClientConnectionError as exc:
        raise HTTPException(503, "Service d’identité indisponible.") from exc
    except (jwt.PyJWTError, ValueError, TypeError, AttributeError) as exc:
        raise unauthorized from exc
