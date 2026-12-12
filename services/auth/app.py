import os
from flask import Flask, request, jsonify, g
from sqlalchemy import select, text
from pathlib import Path
from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parents[2] / ".env")
from prometheus_client import make_wsgi_app
from werkzeug.middleware.dispatcher import DispatcherMiddleware
from db import SessionLocal
from models import User, Role, UserRole
from security import hash_password, verify_password, create_token, require_role

app = Flask(__name__)
from flask_cors import CORS
CORS(app)
app.wsgi_app = DispatcherMiddleware(app.wsgi_app, {"/metrics": make_wsgi_app()})

def roles_of(session, user_id:id)-> list[str]:
    stmt=(
        select(Role.name)
        .join(UserRole, UserRole.role_id==Role.id)
        .where(UserRole.user_id== user_id)
    )
    return list(session.execute(stmt).scalars().all)


@app.get("/health")
def health():
    return jsonify(service="auth", status="ok")

@app.get("/health/live")
def live():
    return jsonify(status="alive")

@app.get("/health/ready")
def ready():
    try:
        with SessionLocal() as s:
            s.execute(text("SELECT 1"))
        return jsonify(status="ready")
    except Exception:
        return jsonify(status="not ready"), 503
    
    
@app.post("/v1/auth/register")
def register():
    data=request.get_json(silent=True) or {}
    email,password= data.get("email"), data.get("password")
    if not email or not password:
        return jsonify(error="email and password required")
    with SessionLocal() as s:
        if s.scalar(select(User).where(User.email== email)):
            return jsonify(error="email already user"), 409
        user= User(email=email, password_hash=hash_password(password))
        s.add(user)
        s.commit()
        return jsonify(id=user.id, email=user.email), 201
    
@app.post("/v1/auth/login")
def login():
    data= request.get_json(silent=True) or {}
    email,password= data.get("email"), data.get("password")
    with SessionLocal() as s:
        user= s.scalar(select(User).where(User.email== email))
        if not user or not user.is_active or not verify_password(password, user.password_hash):
            return jsonify(error="invalid credentials"), 401
        token= create_token(user.id, roles_of(s, user.id))
        return jsonify(access_token=token, token_type="bearer")
    
@app.get("/v1/auth/me")
@require_role()
def me():
    with SessionLocal() as s:
        user=s.get(User, int(g.user_id))
        return jsonify(id=user.id, email=user.email, roles=roles_of(s,user.id))
    
@app.post("/v1/auth/users/<int:user_id>/roles")
@require_role("admin")
def assign_role(user_id):
    role_name = (request.get_json(silent=True) or {}).get("role")
    with SessionLocal() as s:
        