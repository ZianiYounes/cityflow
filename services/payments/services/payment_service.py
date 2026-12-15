"""Couche services : logique metier des paiements, dont l'IDEMPOTENCE (cours 2).

Avec une meme Idempotency-Key, on ne debite jamais deux fois : on renvoie le
paiement deja enregistre (stocke dans Redis).
"""
from config.database import SessionLocal
from config import settings
from config.cache import client as redis_client
from repositories import payment_repository as repo
from schemas.payment_schema import payment_out, payment_row


def create_payment(trip_id, amount_cents, idem_key=None):
    r = redis_client()
    # 1. idempotence : deja vu cette cle ?
    if idem_key and r is not None:
        cached = r.get(f"pay:idem:{idem_key}")
        if cached:
            with SessionLocal() as s:
                p = repo.get(s, int(cached))
                if p:
                    out = payment_out(p)
                    out["idempotent"] = True
                    return out, 200
    # 2. decision + enregistrement
    status = "captured" if amount_cents <= settings.MAX_CENTS else "refused"
    with SessionLocal() as s:
        p = repo.create(s, trip_id, amount_cents, status)
        if idem_key and r is not None:
            r.setex(f"pay:idem:{idem_key}", 3600, p.id)
        out = payment_out(p)
    return out, (201 if status == "captured" else 402)


def get_by_trip(trip_id):
    with SessionLocal() as s:
        return [payment_row(p) for p in repo.by_trip(s, trip_id)]
