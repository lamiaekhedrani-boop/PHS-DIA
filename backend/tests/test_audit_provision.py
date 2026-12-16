from unittest import TestCase
from uuid import UUID

import httpx

from app.modules.audit.provision import ensure_admin_api_scope, grant_view_events


class ProvisionTests(TestCase):
    def test_adds_only_optional_admin_api_scope_and_is_idempotent(self):
        service = str(UUID(int=1))
        scope_id = str(UUID(int=2))
        added = []

        def respond(request):
            if request.url.path.endswith("/clients"):
                return httpx.Response(200, json=[{"clientId": "phs-api", "id": service}])
            if request.url.path.endswith("/client-scopes"):
                return httpx.Response(200, json=[{"id": scope_id, "name": "kc-admin-api"}])
            if request.url.path.endswith("/default-client-scopes"):
                return httpx.Response(200, json=[])
            if request.url.path.endswith(f"/clients/{service}/optional-client-scopes"):
                return httpx.Response(200, json=added)
            self.assertEqual(request.method, "PUT")
            self.assertTrue(request.url.path.endswith(f"/optional-client-scopes/{scope_id}"))
            added.append({"id": scope_id, "name": "kc-admin-api"})
            return httpx.Response(204)

        with httpx.Client(base_url="http://keycloak/admin/realms/test/", transport=httpx.MockTransport(respond)) as admin:
            ensure_admin_api_scope(admin, "phs-api")
            ensure_admin_api_scope(admin, "phs-api")
        self.assertEqual(added, [{"id": scope_id, "name": "kc-admin-api"}])

    def test_does_not_duplicate_scope_already_default(self):
        service = str(UUID(int=11))
        default = [{"id": str(UUID(int=12)), "name": "kc-admin-api"}]
        puts = []

        def respond(request):
            if request.url.path.endswith("/clients"):
                return httpx.Response(200, json=[{"clientId": "phs-api", "id": service}])
            if request.url.path.endswith("/client-scopes"):
                return httpx.Response(200, json=default)
            if request.url.path.endswith("/default-client-scopes"):
                return httpx.Response(200, json=default)
            if request.url.path.endswith("/optional-client-scopes"):
                return httpx.Response(200, json=[])
            puts.append(request.method)
            return httpx.Response(204)

        with httpx.Client(base_url="http://keycloak/admin/realms/test/", transport=httpx.MockTransport(respond)) as admin:
            ensure_admin_api_scope(admin, "phs-api")
        self.assertEqual(puts, [])

    def test_grants_only_view_events_and_retries_idempotently(self):
        service, management, account, role = [str(UUID(int=i)) for i in range(1, 5)]
        representation = {"id": role, "name": "view-events"}
        grants = []

        def respond(request):
            path = request.url.path
            if path.endswith("/clients"):
                name = request.url.params["clientId"]
                return httpx.Response(200, json=[{
                    "clientId": name, "id": service if name == "phs-api" else management,
                }])
            if path.endswith(f"/clients/{service}/service-account-user"):
                return httpx.Response(200, json={"id": account})
            if path.endswith(f"/clients/{management}/roles/view-events"):
                return httpx.Response(200, json=representation)
            self.assertTrue(path.endswith(f"/users/{account}/role-mappings/clients/{management}"))
            if request.method == "GET":
                return httpx.Response(200, json=grants)
            self.assertEqual(request.method, "POST")
            import json
            grants.extend(json.loads(request.content))
            return httpx.Response(204)

        with httpx.Client(base_url="http://keycloak/admin/realms/test/", transport=httpx.MockTransport(respond)) as admin:
            grant_view_events(admin, "phs-api")
            grant_view_events(admin, "phs-api")
        self.assertEqual(grants, [representation])
