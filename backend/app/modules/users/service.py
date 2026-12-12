import logging
from secrets import token_urlsafe
from uuid import UUID

from fastapi import HTTPException, Request
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.rbac import Role
from app.core.security import Identity

from . import repository
from .keycloak import Keycloak
from .models import User
from .schemas import Account, CreatedAccount, UserInput

logger = logging.getLogger(__name__)


def account(user: User) -> Account:
    return Account(id=user.id, username=user.username, email=user.email, firstName=user.first_name,
                   lastName=user.last_name, role=user.role,
                   status="Synchronisation requise" if not user.synchronized else "Actif" if user.active else "Désactivé")


def resolve_identity(db: Session, identity: Identity) -> Account | None:
    user = repository.by_subject(db, identity.subject)
    if user and user.active and user.synchronized and user.role == identity.role:
        return account(user)
    return None


def client_ip(request: Request) -> str | None:
    return request.client.host if request.client else None


def record_denial(db: Session, actor: UUID, request: Request, resource: UUID | None = None):
    repository.audit(db, actor, "acces_refuse", "refuse", client_ip(request), resource)
    db.commit()


def list_accounts(db: Session):
    return [account(user) for user in repository.list_users(db)]


def ensure_available(db: Session, data: UserInput, current: UUID | None = None):
    query = select(User.id).where(or_(User.username == data.username, User.email == data.email))
    if current:
        query = query.where(User.id != current)
    if db.scalar(query):
        raise HTTPException(409, "Identifiant ou adresse e-mail déjà utilisé.")


def apply_profile(user: User, data: UserInput):
    user.username = data.username
    user.email = data.email
    user.first_name = data.firstName
    user.last_name = data.lastName
    user.role = data.role


def create(db: Session, data: UserInput, actor: Account, request: Request) -> CreatedAccount:
    ensure_available(db, data)
    password = f"P1!{token_urlsafe(24)}"
    with Keycloak() as iam:
        subject = iam.create(data)
        try:
            iam.configure(subject, data, update_password=password)
            user = User(keycloak_id=subject, active=True)
            apply_profile(user, data)
            db.add(user)
            db.flush()
            repository.audit(db, actor.id, "compte_cree", "succes", client_ip(request), user.id)
            result = account(user)
            iam.set_active(subject, True)
            db.commit()
        except Exception as exc:
            db.rollback()
            try:
                iam.request("DELETE", f"/users/{subject}")
            except HTTPException:
                logger.error("Nettoyage Keycloak requis pour le compte %s.", subject)
            repository.audit(db, actor.id, "compte_cree", "echec", client_ip(request))
            db.commit()
            if isinstance(exc, IntegrityError):
                raise HTTPException(409, "Identifiant ou adresse e-mail déjà utilisé.") from exc
            raise
    return CreatedAccount(account=result, temporaryPassword=password)


def update(db: Session, user_id: UUID, actor: Account, request: Request, *,
           data: UserInput | None = None, active: bool | None = None) -> Account:
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(404, "Compte introuvable.")
    if data:
        ensure_available(db, data, user.id)
    elif not user.synchronized:
        raise HTTPException(409, "Réenregistrez d’abord les informations et le rôle du compte.")
    action = ("role_modifie" if data.role != user.role else "compte_modifie") if data else (
        "compte_debloque" if active else "compte_desactive"
    )
    profile_only = data is not None and user.synchronized and user.role == data.role
    # En cas d'échec distant, garder le compte inaccessible à l'API jusqu'à un nouvel enregistrement.
    try:
        with Keycloak() as iam:
            if profile_only and data:
                iam.update_profile(user.keycloak_id, data)
            else:
                if data:
                    iam.configure(user.keycloak_id, data)
                iam.set_active(user.keycloak_id, user.active if active is None else active)
    except HTTPException:
        user.synchronized = False
        repository.audit(db, actor.id, action, "echec", client_ip(request), user.id)
        db.commit()
        raise

    if data:
        apply_profile(user, data)
    if active is not None:
        user.active = active
    user.synchronized = True
    repository.audit(db, actor.id, action, "succes", client_ip(request), user.id)
    result = account(user)
    try:
        db.commit()
    except SQLAlchemyError as exc:
        db.rollback()
        try:
            pending = db.get(User, user_id)
            if pending is not None:
                pending.synchronized = False
            repository.audit(db, actor.id, action, "echec", client_ip(request), user_id)
            db.commit()
        except SQLAlchemyError:
            db.rollback()
            logger.error("Réconciliation nécessaire pour le compte %s après confirmation PostgreSQL impossible.", user_id)
        raise HTTPException(503, "Synchronisation à vérifier. Réenregistrez le profil et le rôle du compte.") from exc
    return result


def record_success(db: Session, actor: UUID, request: Request, action: str, resource: UUID):
    repository.audit(db, actor, action, "succes", client_ip(request), resource)


def active_doctors(db: Session) -> dict[UUID, str]:
    doctors = db.scalars(select(User).where(User.role == Role.MEDECIN, User.active, User.synchronized))
    return {doctor.id: f"{doctor.first_name} {doctor.last_name}" for doctor in doctors}


def display_name(db: Session, user_id: UUID) -> str:
    user = db.get(User, user_id)
    return f"{user.first_name} {user.last_name}" if user else "Compte indisponible"
