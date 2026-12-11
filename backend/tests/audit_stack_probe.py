"""Contrôle de recette, à exécuter dans le backend du projet phs-dia-lot1."""
import os
from time import sleep
from unittest.mock import patch
from uuid import UUID

import httpx
from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import engine
from app.modules.audit import collector, repository
from app.modules.audit.provision import client_id, grant_view_events
from app.modules.users.keycloak import Keycloak


def snapshot(db):
    return dict(db.execute(text("SELECT kind, count(*) FROM auth_events GROUP BY kind")).all())


def check_database(events):
    with Session(engine()) as db:
        assert db.scalar(text("SELECT version_num FROM alembic_version")) == "0008_ml_evaluation"
        names = set(db.scalars(text("""
            SELECT relname FROM pg_class WHERE relname IN
            ('auth_events_pkey','alerts_event_id_rule_key','uq_ml_active',
             'uq_user_audit_chain_position','ml_models','ml_datasets')
        """)))
        assert len(names) == 6, names
        columns = set(db.scalars(text("""
            SELECT column_name FROM information_schema.columns WHERE table_name='auth_events'
        """)))
        assert columns == {"id", "occurred_at", "kind", "subject", "ip", "error", "model_score"}
        stored = {row.id: dict(row) for row in db.execute(text("""
            SELECT id, occurred_at, kind, subject, ip, error FROM auth_events
        """)).mappings()}
        assert all(stored.get(key) == value for key, value in events.items()), (
            f"Instantané API {len(events)}, SQL {len(stored)}."
        )
        assert all(row["kind"] == "CLIENT_LOGIN" for key, row in stored.items() if key not in events)
        counts = snapshot(db)
        chain = dict(repository.integrity(db))
        assert chain["valid"] and chain["entries"] > 0
        active = db.execute(text("SELECT version, dataset_id FROM ml_models WHERE status='Actif'")).all()
        assert not active, "La recette fraîche ne doit pas contenir d'actif."
        try:
            db.execute(text("UPDATE user_audit SET action=action"))
        except DBAPIError as exc:
            assert "ajout seul" in str(exc.orig)
            db.rollback()
        else:
            db.rollback()
            raise AssertionError("Le déclencheur d'intégrité n'a pas rejeté UPDATE.")
        print(f"Migration 0008_ml_evaluation, contraintes vérifiées, chaîne : {chain}, actif : aucun.")
        print(f"Instantané Keycloak validé sur les 6 champs : {len(events)} sur {len(stored)} en PostgreSQL, types SQL : {counts}.")
        print(f"Identifiant utilisateur absent : {sum(not row['subject'] for row in stored.values())}.")
        return counts


def events():
    raw = []
    with Keycloak() as iam:
        while True:
            response = iam.http.get(f"{iam.base}/events", params={"max": 100, "first": len(raw)})
            response.raise_for_status()
            page = response.json()
            raw.extend(page)
            if len(page) < 100:
                break
    normalized = [collector.normalize(row) for row in raw]
    return {row["id"]: row for row in normalized}


_collect = collector.collect


def completed_cycle():
    for _ in range(20):
        if _collect():
            return True
        sleep(.1)
    raise AssertionError("Collecte concurrente. Relancer le contrôle.")


def status_cycle():
    with patch.object(collector, "collect", completed_cycle):
        collector.run_collection()


def run():
    config = settings()
    assert config.issuer == "http://localhost:18881/iam/realms/phs-dia"
    assert os.environ["PHS_ADMIN_USERNAME"] == "lot1-admin"
    with httpx.Client(timeout=8) as client:
        token_url = f"{config.keycloak_url}/realms/master/protocol/openid-connect/token"
        response = client.post(token_url, data={
            "grant_type": "password", "client_id": "admin-cli",
            "username": os.environ["KC_BOOTSTRAP_ADMIN_USERNAME"],
            "password": os.environ["KC_BOOTSTRAP_ADMIN_PASSWORD"],
        })
        response.raise_for_status()
        token = response.json()["access_token"]
    with httpx.Client(base_url=f"{config.keycloak_url}/admin/realms/{config.realm}/",
                      headers={"Authorization": f"Bearer {token}"}, timeout=8) as admin:
        realm = admin.get("")
        realm.raise_for_status()
        assert realm.json()["eventsEnabled"]
        for name in ("phs-web", "phs-api"):
            client_id(admin, name)
        service = client_id(admin, "phs-api")
        management = client_id(admin, "realm-management")
        account = admin.get(f"clients/{service}/service-account-user")
        account.raise_for_status()
        subject = UUID(account.json()["id"])
        role_path = f"users/{subject}/role-mappings/clients/{management}"
        roles = admin.get(role_path)
        roles.raise_for_status()
        initial = {role["name"]: role for role in roles.json()}
        assert set(initial) == {"manage-users", "view-realm", "view-events"}
        evidence = events()
        completed_cycle()
        counts = check_database(evidence)
        completed_cycle()
        with Session(engine()) as db:
            again = snapshot(db)
            assert {k: v for k, v in counts.items() if k != "CLIENT_LOGIN"} == {
                k: v for k, v in again.items() if k != "CLIENT_LOGIN"
            }
            assert db.scalar(text("SELECT count(*) FROM auth_events")) == db.scalar(
                text("SELECT count(DISTINCT id) FROM auth_events"))
        print(f"Deux cycles avec recouvrement, événements utilisateurs stables. CLIENT_LOGIN : {counts.get('CLIENT_LOGIN', 0)} → {again.get('CLIENT_LOGIN', 0)}.")
        with patch.object(collector, "Keycloak") as iam:
            iam.return_value.__enter__.return_value.request.return_value.json.return_value = []
            status_cycle()
        assert collector.status()["available"]
        with Session(engine()) as db:
            after_empty = snapshot(db)
        assert {k: v for k, v in again.items() if k != "CLIENT_LOGIN"} == {
            k: v for k, v in after_empty.items() if k != "CLIENT_LOGIN"
        }
        print("Réponse IAM vide simulée sur PostgreSQL réel : succès, aucun événement utilisateur ajouté.")
        status_cycle()
        success = collector.status()
        assert success["available"]
        removed = admin.request("DELETE", role_path, json=[initial["view-events"]])
        try:
            removed.raise_for_status()
            with Keycloak() as iam:
                assert iam.http.get(f"{iam.base}/events", params={"max": 1}).status_code == 403
            try:
                status_cycle()
            except HTTPException as exc:
                assert exc.status_code == 503
            else:
                raise AssertionError("La collecte a accepté une permission retirée.")
            assert not collector.status()["available"]
            assert collector.status()["lastSuccessAt"] == success["lastSuccessAt"]
            print("Sans view-events : Keycloak 403, collecteur indisponible, date de réussite préservée.")
        finally:
            grant_view_events(admin, "phs-api")
        grant_view_events(admin, "phs-api")
        with Keycloak() as iam:
            assert iam.http.get(f"{iam.base}/events", params={"max": 1}).status_code == 200
        status_cycle()
        assert collector.status()["available"]
        effective = admin.get(role_path)
        effective.raise_for_status()
        assert set(initial) == {role["name"] for role in effective.json()}
        print("Droit rétabli sans élargissement : GET /events 200 et reprise de collecte.")


if __name__ == "__main__":
    run()
