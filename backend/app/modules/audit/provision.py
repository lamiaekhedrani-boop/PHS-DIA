"""Attribue le seul droit nécessaire à la collecte sur un realm déjà importé."""

import sys
from uuid import UUID

import httpx

from app.core.config import settings
from app.modules.users.keycloak import Keycloak


def client_id(admin, name):
    response = admin.get("clients", params={"clientId": name})
    response.raise_for_status()
    exact = [client for client in response.json() if client["clientId"] == name]
    if len(exact) != 1:
        raise ValueError(f"Client attendu introuvable ou ambigu : {name}.")
    return UUID(exact[0]["id"])


def ensure_admin_api_scope(admin, service_client):
    service = client_id(admin, service_client)
    response = admin.get("client-scopes")
    response.raise_for_status()
    matches = [scope for scope in response.json() if scope["name"] == "kc-admin-api"]
    if len(matches) != 1:
        raise ValueError("Le scope d’audience administrative attendu est absent ou ambigu.")
    scope = matches[0]
    for mapping_name in ("default-client-scopes", "optional-client-scopes"):
        mappings = f"clients/{service}/{mapping_name}"
        response = admin.get(mappings)
        response.raise_for_status()
        if any(item["name"] == "kc-admin-api" for item in response.json()):
            return
    admin.put(f"clients/{service}/optional-client-scopes/{UUID(scope['id'])}").raise_for_status()


def grant_view_events(admin, service_client):
    service = client_id(admin, service_client)
    management = client_id(admin, "realm-management")
    response = admin.get(f"clients/{service}/service-account-user")
    response.raise_for_status()
    subject = UUID(response.json()["id"])
    mapping = f"users/{subject}/role-mappings/clients/{management}"
    response = admin.get(mapping)
    response.raise_for_status()
    if any(role["name"] == "view-events" for role in response.json()):
        return
    response = admin.get(f"clients/{management}/roles/view-events")
    response.raise_for_status()
    role = response.json()
    if role["name"] != "view-events":
        raise ValueError("Le serveur a renvoyé un rôle inattendu.")
    admin.post(mapping, json=[role]).raise_for_status()


def main():
    config = settings()
    token = sys.stdin.readline(16384).strip()
    if not token:
        sys.exit("Fournissez sur l’entrée standard un jeton d’administration Keycloak autorisé.")
    try:
        with httpx.Client(
            base_url=f"{config.keycloak_url}/admin/realms/{config.realm}/",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        ) as admin:
            ensure_admin_api_scope(admin, config.service_client)
            grant_view_events(admin, config.service_client)
    except httpx.HTTPStatusError as exc:
        sys.exit(f"Attribution Keycloak refusée ou impossible (HTTP {exc.response.status_code}).")
    except (httpx.RequestError, KeyError, ValueError):
        sys.exit("Attribution impossible. Vérifiez la connexion et la configuration du realm.")
    with Keycloak() as iam:
        response = iam.http.get(f"{iam.base}/events", params={"max": 1})
    if response.status_code != 200:
        sys.exit(f"Lecture des événements non confirmée (HTTP {response.status_code}).")
    print("Lecture des événements Keycloak confirmée pour le compte de service.")


if __name__ == "__main__":
    main()
