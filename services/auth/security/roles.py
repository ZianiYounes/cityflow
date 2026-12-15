"""Couche security : controle d'acces par role (RBAC)."""
from functools import wraps
import jwt
from flask import jsonify, g
from .jwt import decode_token, bearer_token


def require_role(*roles):
    """Decore une route : exige un JWT valide, et un des roles si precises."""
    def deco(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            token = bearer_token()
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
