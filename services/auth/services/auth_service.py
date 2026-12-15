"""Couche services : logique metier du service auth."""
import os
from config.database import SessionLocal
from config import settings
from security import hash_password, verify_password, create_token
from repositories import user_repository as repo
from schemas.user_schema import user_out, user_detail


def register(email, password):
    with SessionLocal() as s:
        if repo.by_email(s, email):
            return None
        return user_out(repo.create(s, email, hash_password(password)))


def login(email, password):
    with SessionLocal() as s:
        user = repo.by_email(s, email)
        if not user or not user.is_active or not verify_password(password, user.password_hash):
            return None
        return create_token(user.id, repo.roles_of(s, user.id))


def me(user_id):
    with SessionLocal() as s:
        u = repo.by_id(s, int(user_id))
        return user_detail(u, repo.roles_of(s, u.id))


def list_users():
    with SessionLocal() as s:
        return [user_detail(u, repo.roles_of(s, u.id)) for u in repo.all_users(s)]


def assign_role(user_id, role_name):
    with SessionLocal() as s:
        role = repo.role_by_name(s, role_name)
        if not role or not repo.by_id(s, user_id):
            return None
        repo.add_role(s, user_id, role.id)
        return {"user_id": user_id, "role": role_name}


def seed_admin():
    try:
        with SessionLocal() as s:
            if repo.first_user(s):
                return
            u = repo.create(s, settings.ADMIN_EMAIL, hash_password(settings.ADMIN_PASSWORD))
            admin = repo.role_by_name(s, "admin")
            if admin:
                repo.add_role(s, u.id, admin.id)
            print(f"[seed] admin cree : {settings.ADMIN_EMAIL} / {settings.ADMIN_PASSWORD}", flush=True)
    except Exception as exc:
        print(f"[seed] ignore ({exc})", flush=True)
