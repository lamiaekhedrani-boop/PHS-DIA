from time import time
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import MagicMock, patch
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
            {"exp": int(time()) - 1}, {"exp": str(self.claims["exp"])},
            {"nbf": int(time()) + 10}, {"iat": int(time()) + 10}, {"typ": "ID"}, {"sub": "invalid"},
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


    def test_rejects_unreadable_token_and_unknown_signing_key(self):
        malformed = HTTPAuthorizationCredentials(scheme="Bearer", credentials="jeton-invalide")
        with self.assertRaises(HTTPException) as error:
            security.authenticate(malformed)
        self.assertEqual(error.exception.status_code, 401)
        with patch.object(security, "jwks") as keys:
            keys.return_value.get_signing_key_from_jwt.side_effect = jwt.PyJWKClientError("Clé inconnue")
            with self.assertRaises(HTTPException) as error:
                security.authenticate(self.credentials())
        self.assertEqual(error.exception.status_code, 401)
        self.introspection.assert_not_called()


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

class AccountSynchronizationTests(TestCase):
    def test_iam_failure_marks_account_out_of_sync_and_audits(self):
        from fastapi import Request
        from app.modules.users import service

        user = SimpleNamespace(id=uuid4(), keycloak_id=uuid4(), synchronized=True, active=True)
        actor = SimpleNamespace(id=uuid4())
        db = MagicMock()
        db.get.return_value = user
        request = Request({"type": "http", "client": ("192.0.2.1", 0)})
        with patch.object(service, "Keycloak") as iam, patch.object(service.repository, "audit") as audit:
            iam.return_value.__enter__.return_value.set_active.side_effect = HTTPException(503)
            with self.assertRaises(HTTPException) as error:
                service.update(db, user.id, actor, request, active=False)
            self.assertEqual(error.exception.status_code, 503)
        self.assertFalse(user.synchronized)
        audit.assert_called_once_with(db, actor.id, "compte_desactive", "echec", "192.0.2.1", user.id)
        db.commit.assert_called_once()

    def test_postgres_commit_failure_marks_account_for_reconciliation(self):
        from fastapi import Request
        from sqlalchemy.exc import SQLAlchemyError

        from app.modules.users import service
        from app.modules.users.schemas import UserInput

        actor = SimpleNamespace(id=uuid4())
        profile = UserInput(username="recette", email="recette@example.org", firstName="Avant",
                            lastName="Recette", role=Role.ASSISTANT)
        user = SimpleNamespace(id=uuid4(), keycloak_id=uuid4(), active=True, synchronized=True)
        service.apply_profile(user, profile)
        db = MagicMock()
        db.get.return_value = user
        db.scalar.return_value = None
        db.commit.side_effect = [SQLAlchemyError("indisponible"), None]
        request = Request({"type": "http", "client": ("192.0.2.1", 0)})
        with patch.object(service, "Keycloak") as iam, patch.object(service.repository, "audit") as audit:
            with self.assertRaises(HTTPException) as error:
                service.update(db, user.id, actor, request, data=profile.model_copy(update={"firstName": "Après"}))
            self.assertEqual(error.exception.status_code, 503)
            iam.return_value.__enter__.return_value.update_profile.assert_called_once()
        self.assertFalse(user.synchronized)
        audit.assert_called_with(db, actor.id, "compte_modifie", "echec", "192.0.2.1", user.id)
        db.rollback.assert_called_once()

    def test_creation_compensates_after_remote_enable_failure(self):
        from fastapi import Request

        from app.modules.users import service
        from app.modules.users.schemas import UserInput

        actor = SimpleNamespace(id=uuid4())
        profile = UserInput(username="recette", email="recette@example.org", firstName="Compte",
                            lastName="Recette", role=Role.ASSISTANT)
        request = Request({"type": "http", "client": ("192.0.2.1", 0)})
        db = MagicMock()
        db.scalar.return_value = None
        db.flush.side_effect = lambda: setattr(db.add.call_args.args[0], "id", uuid4())
        with patch.object(service, "Keycloak") as iam, patch.object(service.repository, "audit") as audit:
            remote = iam.return_value.__enter__.return_value
            remote.create.return_value = uuid4()
            remote.set_active.side_effect = HTTPException(503)
            with self.assertRaises(HTTPException) as error:
                service.create(db, profile, actor, request)
            self.assertEqual(error.exception.status_code, 503)
            remote.request.assert_called_once_with("DELETE", f"/users/{remote.create.return_value}")
        db.rollback.assert_called_once()
        audit.assert_called_with(db, actor.id, "compte_cree", "echec", "192.0.2.1")

    def test_role_change_and_unlock_failure_require_manual_reconciliation(self):
        from fastapi import Request

        from app.modules.users import service
        from app.modules.users.schemas import UserInput

        actor = SimpleNamespace(id=uuid4())
        request = Request({"type": "http", "client": ("192.0.2.1", 0)})
        profile = UserInput(username="recette", email="recette@example.org", firstName="Recette",
                            lastName="Compte", role=Role.MEDECIN)
        for action, method, arguments in (
            ("role_modifie", "configure", {"data": profile}),
            ("compte_debloque", "set_active", {"active": True}),
        ):
            with self.subTest(action=action):
                user = SimpleNamespace(id=uuid4(), keycloak_id=uuid4(), synchronized=True,
                                       active=False, role=Role.ASSISTANT)
                db = MagicMock()
                db.get.return_value = user
                db.scalar.return_value = None
                with patch.object(service, "Keycloak") as iam, patch.object(service.repository, "audit") as audit:
                    remote = iam.return_value.__enter__.return_value
                    getattr(remote, method).side_effect = HTTPException(503)
                    with self.assertRaises(HTTPException) as error:
                        service.update(db, user.id, actor, request, **arguments)
                    self.assertEqual(error.exception.status_code, 503)
                self.assertFalse(user.synchronized)
                self.assertFalse(user.active)
                self.assertEqual(user.role, Role.ASSISTANT)
                audit.assert_called_once_with(db, actor.id, action, "echec", "192.0.2.1", user.id)
