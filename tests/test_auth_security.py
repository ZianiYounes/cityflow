"""Tests unitaires du module de securite auth (JWT + hash). Sans DB ni serveur."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "services", "auth"))
import security  # noqa: E402


def test_jwt_roundtrip():
    token = security.create_token(1, ["admin"])
    claims = security.decode_token(token)
    assert claims["sub"] == "1"
    assert "admin" in claims["roles"]


def test_password_hash_and_verify():
    hashed = security.hash_password("secret123")
    assert security.verify_password("secret123", hashed)
    assert not security.verify_password("mauvais", hashed)
