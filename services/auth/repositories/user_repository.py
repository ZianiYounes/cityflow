"""Couche repositories : acces base pour auth (aucune logique metier ici)."""
from sqlalchemy import select
from models import User, Role, UserRole


def by_email(session, email):
    return session.scalar(select(User).where(User.email == email))


def by_id(session, user_id):
    return session.get(User, user_id)


def first_user(session):
    return session.scalar(select(User))


def create(session, email, password_hash):
    u = User(email=email, password_hash=password_hash)
    session.add(u)
    session.commit()
    return u


def roles_of(session, user_id):
    stmt = (select(Role.name)
            .join(UserRole, UserRole.role_id == Role.id)
            .where(UserRole.user_id == user_id))
    return list(session.execute(stmt).scalars().all())


def all_users(session):
    return session.execute(select(User)).scalars().all()


def role_by_name(session, name):
    return session.scalar(select(Role).where(Role.name == name))


def add_role(session, user_id, role_id):
    if not session.get(UserRole, {"user_id": user_id, "role_id": role_id}):
        session.add(UserRole(user_id=user_id, role_id=role_id))
        session.commit()
