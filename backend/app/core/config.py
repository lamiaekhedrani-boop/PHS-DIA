import os
from functools import cache
from typing import NamedTuple


class Settings(NamedTuple):
    database_url: str
    keycloak_url: str
    issuer: str
    audience: str
    frontend_client: str
    service_client: str
    service_secret: str

    @property
    def realm(self) -> str:
        return self.issuer.rsplit("/", 1)[1]

    @property
    def internal_realm(self) -> str:
        return f"{self.keycloak_url}/realms/{self.realm}"


@cache
def settings() -> Settings:
    return Settings(
        database_url=os.environ["DATABASE_URL"],
        keycloak_url=os.environ["KEYCLOAK_URL"].rstrip("/"),
        issuer=os.environ["KEYCLOAK_ISSUER"].rstrip("/"),
        audience=os.environ["JWT_AUDIENCE"],
        frontend_client=os.environ["KEYCLOAK_CLIENT_ID"],
        service_client=os.environ["KEYCLOAK_SERVICE_CLIENT"],
        service_secret=os.environ["KEYCLOAK_CLIENT_SECRET"],
    )
