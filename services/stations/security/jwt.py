"""Couche security : encodage/decodage du JWT (HS256)."""
import os
import datetime
import jwt
from flask import request

JWT_SECRET = os.getenv("JWT_SECRET", "change_me")
JWT_ALG = "HS256"
EXPIRE_MIN = int(os.getenv("JWT_EXPIRE_MINUTES", "15"))


def create_token(user_id, roles):
    now = datetime.datetime.now(datetime.timezone.utc)
    return jwt.encode(
        {"sub": str(user_id), "roles": roles, "iat": now,
         "exp": now + datetime.timedelta(minutes=EXPIRE_MIN)},
        JWT_SECRET, algorithm=JWT_ALG,
    )


def decode_token(token):
    return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALG])


def bearer_token():
    h = request.headers.get("Authorization", "")
    return h.split(" ", 1)[1] if h.startswith("Bearer ") else None
