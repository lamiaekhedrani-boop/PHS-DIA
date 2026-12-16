from uuid import UUID

from .rbac import Role


def can_manage_patient(role: Role, actor_id: UUID, creator_id: UUID) -> bool:
    return role == Role.ADMIN_HOSP or (role == Role.ASSISTANT and actor_id == creator_id)


def can_read_record(role: Role, *, actively_assigned: bool) -> bool:
    return role == Role.MEDECIN and actively_assigned


def can_edit_entry(role: Role, actor_id: UUID, author_id: UUID, *, actively_assigned: bool) -> bool:
    return can_read_record(role, actively_assigned=actively_assigned) and actor_id == author_id
