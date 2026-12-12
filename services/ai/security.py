import os
import datetime
from functools import wraps

import jwt
from flask import request, jsonify, g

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


def _bearer():
    h = request.headers.get("Authorization", "")
    return h.split(" ", 1)[1] if h.startswith("Bearer ") else None


def require_role(*roles):
    def deco(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            token = _bearer()
            if not token:
                return jsonify(error="missing token"), 401
            try:
                claims = decode_token(token)
            except jwt.ExpiredSignatureError:
                return jsonify(error="token expired"), 401
            except jwt.InvalidTokenError:
                return jsonify(error="invalid token"), 401
            g.user_id = claims.get("sub")
            g.roles = claims.get("roles", [])
            if roles and not (set(roles) & set(g.roles)):
                return jsonify(error="forbidden", need=list(roles)), 403
            return fn(*args, **kwargs)
        return wrapper
    return deco
