"""Prépare un nouveau flux navigateur avant de le lier à un realm existant."""

import sys
from urllib.parse import quote

import httpx

from app.core.config import settings

BROWSER = "PHS navigateur SSO"
FORM = "PHS formulaire SSO"
MFA = "PHS TOTP SSO"


def executions(admin, flow):
    return f"authentication/flows/{quote(flow, safe='')}/executions"


def configure(admin, previous):
    if previous == BROWSER:
        return
    status = admin.post("authentication/flows", json={
        "alias": BROWSER, "providerId": "basic-flow", "topLevel": True, "builtIn": False,
    })
    status.raise_for_status()

    def add(parent, *, requirement, provider=None, child=None, priority):
        path = executions(admin, parent)
        if child:
            admin.post(f"{path}/flow", json={"alias": child, "type": "basic-flow", "priority": priority}).raise_for_status()
        else:
            admin.post(f"{path}/execution", json={"provider": provider, "priority": priority}).raise_for_status()
        response = admin.get(path)
        response.raise_for_status()
        matching = [
            item for item in response.json() if item["level"] == 0 and
            (item.get("displayName") == child if child else item.get("providerId") == provider)
        ]
        if len(matching) != 1:
            raise ValueError("La nouvelle exécution Keycloak n’a pas été trouvée.")
        item = matching[0]
        admin.put(path, json={**item, "requirement": requirement, "priority": priority}).raise_for_status()
        return item["id"]

    add(BROWSER, provider="auth-cookie", requirement="ALTERNATIVE", priority=10)
    add(BROWSER, child=FORM, requirement="ALTERNATIVE", priority=20)
    add(FORM, provider="auth-username-password-form", requirement="REQUIRED", priority=10)
    add(FORM, child=MFA, requirement="CONDITIONAL", priority=20)
    condition = add(MFA, provider="conditional-user-role", requirement="REQUIRED", priority=10)
    admin.post(f"authentication/executions/{condition}/config", json={
        "alias": "PHS rôle MFA SSO", "config": {"condUserRole": "MFA_REQUIRED", "negate": "false"},
    }).raise_for_status()
    add(MFA, provider="auth-otp-form", requirement="REQUIRED", priority=20)
    admin.put("", json={"browserFlow": BROWSER}).raise_for_status()


def main():
    config = settings()
    token = sys.stdin.readline(16384).strip()
    if not token:
        sys.exit("Fournissez un jeton d’administration Keycloak autorisé sur l’entrée standard.")
    try:
        with httpx.Client(base_url=f"{config.keycloak_url}/admin/realms/{config.realm}/",
                          headers={"Authorization": f"Bearer {token}"}, timeout=10) as admin:
            response = admin.get("")
            response.raise_for_status()
            previous = response.json()["browserFlow"]
            if previous not in {"PHS navigateur", BROWSER}:
                sys.exit("Le realm utilise un flux inattendu. Aucun changement appliqué.")
            # Le flux déjà corrigé par import utilise son alias d’origine.
            if previous == "PHS navigateur":
                current = admin.get(executions(admin, previous))
                current.raise_for_status()
                if any(item.get("providerId") == "auth-cookie" and item.get("level") == 0
                       and item.get("requirement") == "ALTERNATIVE" for item in current.json()):
                    print("Le flux navigateur du realm utilise déjà le cookie SSO.")
                    return
            configure(admin, previous)
    except httpx.HTTPStatusError as exc:
        sys.exit(f"Configuration Keycloak non terminée (HTTP {exc.response.status_code}).")
    except (httpx.RequestError, KeyError, ValueError):
        sys.exit("Configuration Keycloak non terminée. Vérifiez le realm et son accès.")
    print("Flux navigateur SSO lié. Le flux précédent reste disponible.")


if __name__ == "__main__":
    main()
