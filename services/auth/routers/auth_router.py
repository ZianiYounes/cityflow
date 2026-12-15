"""Couche routers : endpoints REST (aucune logique metier, delegue aux services)."""
from flask import Blueprint, request, jsonify, g
from security import require_role
from services import auth_service

bp = Blueprint("auth", __name__)


@bp.post("/v1/auth/register")
def register():
    d = request.get_json(silent=True) or {}
    if not d.get("email") or not d.get("password"):
        return jsonify(error="email and password required"), 400
    out = auth_service.register(d["email"], d["password"])
    if out is None:
        return jsonify(error="email already used"), 409
    return jsonify(out), 201


@bp.post("/v1/auth/login")
def login():
    d = request.get_json(silent=True) or {}
    token = auth_service.login(d.get("email"), d.get("password"))
    if token is None:
        return jsonify(error="invalid credentials"), 401
    return jsonify(access_token=token, token_type="bearer")


@bp.get("/v1/auth/me")
@require_role()
def me():
    return jsonify(auth_service.me(g.user_id))


@bp.get("/v1/auth/users")
@require_role("admin")
def list_users():
    return jsonify(auth_service.list_users())


@bp.post("/v1/auth/users/<int:user_id>/roles")
@require_role("admin")
def assign_role(user_id):
    role = (request.get_json(silent=True) or {}).get("role")
    out = auth_service.assign_role(user_id, role)
    if out is None:
        return jsonify(error="unknown user or role"), 404
    return jsonify(out), 200
