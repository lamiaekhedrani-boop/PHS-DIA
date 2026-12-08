from time import time
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch
from uuid import uuid4

import jwt
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials

from app.core import security
from app.core.abac import can_edit_entry, can_manage_patient, can_read_record
from app.core.rbac import Role


class JWTTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        cls.other_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)

    def setUp(self):
        self.subject = uuid4()
        self.claims = {
            "iss": "https://auth.example.org/realms/phs-dia", "aud": "phs-api", "azp": "phs-web",
            "typ": "Bearer", "sub": str(self.subject), "iat": int(time()) - 10, "exp": int(time()) + 60,
            "realm_access": {"roles": ["ADMIN_SYS", "MFA_REQUIRED"]},
        }
        config = patch.object(security, "settings", return_value=SimpleNamespace(
            issuer=self.claims["iss"], audience="phs-api", frontend_client="phs-web"))
        keys = patch.object(security, "jwks")
        introspection = patch.object(security, "session_is_active", return_value=True)
        for dependency in (config, keys, introspection):
            self.addCleanup(dependency.stop)
        config.start()
        keys.start().return_value.get_signing_key_from_jwt.return_value.key = self.key.public_key()
        self.introspection = introspection.start()

    def credentials(self, claims=None, key=None):
        value = jwt.encode(claims or self.claims, key or self.key, algorithm="RS256", headers={"kid": "test"})
        return HTTPAuthorizationCredentials(scheme="Bearer", credentials=value)

    def test_accepts_signed_access_token(self):
        self.assertEqual(security.authenticate(self.credentials()), security.Identity(self.subject, Role.ADMIN_SYS))

    def test_refuses_missing_revoked_and_invalid_tokens(self):
        invalid = [None, self.credentials(key=self.other_key)]
        for claims in (
            {"iss": "https://other.example.org"}, {"aud": "other-api"}, {"azp": "other-client"},
            {"exp": int(time()) - 1}, {"typ": "ID"}, {"sub": "invalid"},
            {"realm_access": {"roles": ["MEDECIN", "ADMIN_SYS"]}}, {"realm_access": []},
        ):
            invalid.append(self.credentials({**self.claims, **claims}))
        for credentials in invalid:
            with self.subTest(credentials_present=credentials is not None):
                with self.assertRaises(HTTPException) as error:
                    security.authenticate(credentials)
                self.assertEqual(error.exception.status_code, 401)
        self.introspection.assert_not_called()
        self.introspection.return_value = False
        with self.assertRaises(HTTPException) as error:
            security.authenticate(self.credentials())
        self.assertEqual(error.exception.status_code, 401)


class ABACTests(TestCase):
    def test_ownership_and_active_assignment(self):
        actor, other = uuid4(), uuid4()
        self.assertTrue(can_manage_patient(Role.ASSISTANT, actor, actor))
        self.assertFalse(can_manage_patient(Role.ASSISTANT, actor, other))
        self.assertTrue(can_manage_patient(Role.ADMIN_HOSP, actor, other))
        self.assertFalse(can_manage_patient(Role.ADMIN_SYS, actor, actor))
        self.assertFalse(can_read_record(Role.ADMIN_HOSP, actively_assigned=True))
        self.assertFalse(can_read_record(Role.MEDECIN, actively_assigned=False))
        self.assertTrue(can_edit_entry(Role.MEDECIN, actor, actor, actively_assigned=True))
        self.assertFalse(can_edit_entry(Role.MEDECIN, actor, other, actively_assigned=True))
        self.assertFalse(can_edit_entry(Role.MEDECIN, actor, actor, actively_assigned=False))


class AccountSchemaTests(TestCase):
    def test_reads_existing_account_with_local_email_domain(self):
        from pydantic import ValidationError

        from app.modules.users.schemas import Account, UserInput

        profile = dict(username="admin.sys", email="admin@phs.test", firstName="Admin",
                       lastName="Système", role=Role.ADMIN_SYS)
        self.assertEqual(Account(**profile, id=uuid4(), status="Actif").email, profile["email"])
        with self.assertRaises(ValidationError):
            UserInput(**profile)
