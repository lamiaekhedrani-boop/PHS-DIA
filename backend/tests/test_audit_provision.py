from unittest import TestCase
from uuid import UUID

import httpx

from app.modules.audit.provision import grant_view_events


class ProvisionTests(TestCase):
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
