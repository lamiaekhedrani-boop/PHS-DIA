from uuid import UUID

import httpx
from fastapi import HTTPException

from app.core.config import settings
from app.core.rbac import Role

from .schemas import UserInput


class Keycloak:
    def __enter__(self):
        self.http = httpx.Client(timeout=5)
        try:
            config = settings()
            response = self.http.post(
                f"{config.internal_realm}/protocol/openid-connect/token",
                data={"grant_type": "client_credentials", "client_id": config.service_client,
                      "client_secret": config.service_secret, "scope": "kc-admin-api"},
            )
            response.raise_for_status()
            self.http.headers["Authorization"] = f"Bearer {response.json()['access_token']}"
            self.base = f"{config.keycloak_url}/admin/realms/{config.realm}"
            return self
        except (httpx.HTTPError, ValueError, KeyError) as exc:
            self.http.close()
            raise HTTPException(503, "Service d’identité indisponible.") from exc

    def __exit__(self, *exc):
        self.http.close()

    def request(self, method: str, path: str, **kwargs):
        try:
            response = self.http.request(method, f"{self.base}{path}", **kwargs)
            if response.status_code == 409:
                raise HTTPException(409, "Identifiant ou adresse e-mail déjà utilisé.")
            response.raise_for_status()
            return response
        except httpx.HTTPError as exc:
            raise HTTPException(503, "La synchronisation avec le service d’identité a échoué.") from exc

    @staticmethod
    def profile(data: UserInput):
        return data.model_dump(exclude={"role"})

    def create(self, data: UserInput):
        response = self.request("POST", "/users", json={**self.profile(data), "enabled": False})
        return UUID(response.headers["Location"].rstrip("/").rsplit("/", 1)[1])

    def configure(self, subject: UUID, data: UserInput, *, update_password: str | None = None):
        path = f"/users/{subject}"
        self.request("PUT", path, json={**self.profile(data), "enabled": False})
        self.request("POST", f"{path}/logout")
        roles_path = f"{path}/role-mappings/realm"
        existing = self.request("GET", roles_path).json()
        removed = [role for role in existing if role["name"] in set(Role) - {data.role}]
        if removed:
            self.request("DELETE", roles_path, json=removed)
        if not any(role["name"] == data.role for role in existing):
            role = self.request("GET", f"/roles/{data.role}").json()
            self.request("POST", roles_path, json=[role])
        if update_password is not None:
            self.request("PUT", f"{path}/reset-password", json={
                "type": "password", "value": update_password, "temporary": True,
            })

    def update_profile(self, subject: UUID, data: UserInput):
        self.request("PUT", f"/users/{subject}", json=self.profile(data))

    def set_active(self, subject: UUID, active: bool):
        path = f"/users/{subject}"
        if active:
            self.request("DELETE", f"/attack-detection/brute-force/users/{subject}")
        self.request("PUT", path, json={"enabled": active})
        if not active:
            self.request("POST", f"{path}/logout")
