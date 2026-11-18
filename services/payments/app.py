from pathlib import Path
from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parents[2] / ".env")

import os
from flask import Flask, request, jsonify
from sqlalchemy import select
from prometheus_client import make_wsgi_app
from werkzeug.middleware.dispatcher import DispatcherMiddleware

from db import SessionLocal
from models import Payment
from security import require_role

app = Flask(__name__)
app.wsgi_app = DispatcherMiddleware(app.wsgi_app, {"/metrics": make_wsgi_app()})
MAX_CENTS = int(os.getenv("PAYMENT_MAX_CENTS", "10000"))

try:
    import redis
    _r = redis.Redis.from_url(os.getenv("REDIS_URL", "redis://localhost:6379/0"))
    _r.ping()
except Exception:
    _r = None


@app.get("/health")
def health():
    return jsonify(service="payments", status="ok")


@app.post("/v1/payments")
@require_role("service_account", "admin")
def create_payment():
    data = request.get_json(silent=True) or {}
    trip_id, amount = data.get("trip_id"), data.get("amount_cents")
    if trip_id is None or amount is None:
        return jsonify(error="trip_id and amount_cents required"), 400
    key = request.headers.get("Idempotency-Key")
    if key and _r is not None:
        cached = _r.get(f"pay:idem:{key}")
        if cached:
            with SessionLocal() as s:
                p = s.get(Payment, int(cached))
                if p:
                    return jsonify(id=p.id, trip_id=p.trip_id, status=p.status, idempotent=True), 200
    status = "captured" if amount <= MAX_CENTS else "refused"
    with SessionLocal() as s:
        p = Payment(trip_id=trip_id, amount_cents=amount, status=status)
        s.add(p)
        s.commit()
        if key and _r is not None:
            _r.setex(f"pay:idem:{key}", 3600, p.id)
        return jsonify(id=p.id, trip_id=p.trip_id, amount_cents=p.amount_cents,
                       status=p.status), (201 if status == "captured" else 402)


@app.get("/v1/payments/trip/<int:trip_id>")
@require_role("analyst", "admin", "service_account")
def get_by_trip(trip_id):
    with SessionLocal() as s:
        rows = s.execute(select(Payment).where(Payment.trip_id == trip_id)).scalars().all()
        return jsonify([{"id": p.id, "amount_cents": p.amount_cents, "status": p.status} for p in rows])


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "8003")))