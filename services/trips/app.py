import random, datetime
import os
import requests
from flask import Flask, request, jsonify, g
from sqlalchemy import select, func, text
from pathlib import Path
from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parents[2] / ".env")
from prometheus_client import make_wsgi_app
from werkzeug.middleware.dispatcher import DispatcherMiddleware
from db import SessionLocal
from models import Trip
from security import require_role, create_token
from resilience import CircuitBreaker, call
from grpc_fraud import check_fraud

app = Flask(__name__)
from flask_cors import CORS
CORS(app)
app.wsgi_app = DispatcherMiddleware(app.wsgi_app, {"/metrics": make_wsgi_app()})
FLEET_URL = os.getenv("FLEET_URL", "http://localhost:8005")
PAYMENTS_URL = os.getenv("PAYMENTS_URL", "http://localhost:8003")
DEFAULT_PRICE = int(os.getenv("DEFAULT_PRICE_CENTS", "250"))
payments_cb = CircuitBreaker()


def service_headers():
    return {"Authorization": f"Bearer {create_token(0, ['service_account'])}"}


def reserve_vehicle(vehicle_id, headers):
    try:
        r = requests.post(f"{FLEET_URL}/v1/fleet/{vehicle_id}/reserve", headers=headers, timeout=2)
        return r.status_code == 200
    except requests.RequestException:
        print("[saga] fleet indisponible, reservation simulee", flush=True)
        return True  


def release_vehicle(vehicle_id, headers):
    try:
        requests.post(f"{FLEET_URL}/v1/fleet/{vehicle_id}/release", headers=headers, timeout=2)
    except requests.RequestException:
        pass

@app.get("/health")
def health():
    return jsonify(service="trips", status="ok")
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
        return jsonify(status="not_ready"), 503


def trip_links(trip_id, status):
    """HATEOAS (cours 4) : les actions possibles selon l'etat du trajet."""
    links = {"self": {"href": f"/v1/trips/{trip_id}", "method": "GET"}}
    if status in ("reserved", "ongoing"):
        links["cancel"] = {"href": f"/v1/trips/{trip_id}/cancel", "method": "POST"}
        links["track"] = {"href": f"/v1/trips/{trip_id}/track", "method": "GET"}
    if status == "finished":
        links["receipt"] = {"href": f"/v1/files?kind=recu&trip={trip_id}", "method": "GET"}
    return links


@app.post("/v1/trips")
@require_role()
def create_trip():
    data = request.get_json(silent=True) or {}
    vehicle_id = data.get("vehicle_id")
    start_station_id = data.get("start_station_id")
    amount = data.get("amount_cents", DEFAULT_PRICE)
    if vehicle_id is None or start_station_id is None:
        return jsonify(error="vehicle_id and start_station_id required"), 400

    user_id = int(g.user_id)
    headers = service_headers()
    if not reserve_vehicle(vehicle_id, headers):
        return jsonify(error="vehicle not available"), 409
    if not check_fraud(user_id, vehicle_id, amount):
        release_vehicle(vehicle_id, headers)
        return jsonify(error="fraud_suspected", status="cancelled"), 402

    # 2. creer le trajet
    with SessionLocal() as s:
        trip = Trip(user_id=user_id, vehicle_id=vehicle_id,
                    start_station_id=start_station_id,
                    price_cents=amount, status="reserved")
        s.add(trip)
        s.commit()
        trip_id = trip.id
    try:
        pay = call(
            "POST", f"{PAYMENTS_URL}/v1/payments", payments_cb, retries=2, timeout=3,
            json={"trip_id": trip_id, "amount_cents": amount},
            headers={**headers, "Idempotency-Key": f"trip-{trip_id}"},
        )
        ok = pay.status_code in (200, 201)
    except Exception:
        ok = False

    if not ok:
        release_vehicle(vehicle_id, headers)
        with SessionLocal() as s:
            t = s.get(Trip, trip_id)
            t.status = "cancelled"
            s.commit()
        return jsonify(trip_id=trip_id, status="cancelled", reason="payment refused"), 402

    with SessionLocal() as s:
        t = s.get(Trip, trip_id)
        t.status = "ongoing"
        s.commit()
    return jsonify(trip_id=trip_id, status="ongoing"), 201

@app.get("/v1/trips")
@require_role()
def list_trips():
    limit = min(int(request.args.get("limit", 100)), 500)
    with SessionLocal() as s:
        rows = s.execute(select(Trip).order_by(Trip.id.desc()).limit(limit)).scalars().all()
        return jsonify([
            {"id": t.id, "user_id": t.user_id, "vehicle_id": t.vehicle_id,
             "start_station_id": t.start_station_id, "status": t.status, "price_cents": t.price_cents}
            for t in rows
        ])

@app.get("/v1/trips/stats")
@require_role("admin", "analyst")
def stats():
    with SessionLocal() as s:
        total = s.scalar(select(func.count()).select_from(Trip)) or 0
        revenue = s.scalar(
            select(func.coalesce(func.sum(Trip.price_cents), 0))
            .where(Trip.status != "cancelled")) or 0
        by_status = dict(
            s.execute(select(Trip.status, func.count()).group_by(Trip.status)).all())
        rows = s.execute(text(
            "SELECT to_char(date_trunc('week', started_at), 'IYYY-\"S\"IW') AS semaine, "
            "count(*) AS trajets, "
            "coalesce(sum(price_cents) FILTER (WHERE status <> 'cancelled'), 0) AS rev "
            "FROM trips.trips GROUP BY 1 ORDER BY 1 DESC LIMIT 12")).all()
        by_week = [{"semaine": r[0], "trajets": r[1], "revenue_cents": int(r[2])} for r in rows]
    return jsonify(total_trips=total, revenue_cents=int(revenue),
                   by_status=by_status, by_week=by_week)

@app.post("/v1/trips/loadtest")
@require_role("admin")
def loadtest():
    data = request.get_json(silent=True) or {}
    n = min(int(data.get("n", 500)), 5000)
    now = datetime.datetime.now(datetime.timezone.utc)
    statuses = ["completed"] * 8 + ["ongoing", "cancelled"]
    with SessionLocal() as s:
        for _ in range(n):
            started = now - datetime.timedelta(
                days=random.randint(0, 70), minutes=random.randint(0, 1440))
            s.add(Trip(
                user_id=random.randint(1, 50),
                vehicle_id=random.randint(1, 300),
                start_station_id=random.randint(1, 60),
                price_cents=random.randint(150, 900),
                status=random.choice(statuses),
                started_at=started,
            ))
        s.commit()
    return jsonify(inserted=n, status="ok"), 201


@app.get("/v1/trips/<int:trip_id>")
@require_role()
def get_trip(trip_id):
    with SessionLocal() as s:
        t = s.get(Trip, trip_id)
        if not t:
            return jsonify(error="not found"), 404
        return jsonify(id=t.id, user_id=t.user_id, vehicle_id=t.vehicle_id,
                       status=t.status, price_cents=t.price_cents,
                       _links=trip_links(t.id, t.status))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "8002")))
    
    
@app.post("/v1/trips/<int:trip_id>/end")
@require_role() 
def end_trip(trip_id):
    user_id = int(g.user_id)
    headers = service_headers()
    with SessionLocal() as s:
        t = s.get(Trip, trip_id)
        if t is None:
            return jsonify(error="trip_not_found"), 404
        if t.user_id != user_id and "admin" not in g.roles:
            return jsonify(error="forbidden"), 403
        if t.status not in ("ongoing", "reserved"):
            return jsonify(error="trip_not_active", status=t.status), 409
        now = datetime.datetime.now(datetime.timezone.utc)
        started = t.started_at or now
        if started.tzinfo is None:
            started = started.replace(tzinfo=datetime.timezone.utc)
        minutes = max(0, round((now - started).total_seconds() / 60.0))
        UNLOCK, PER_MIN = 100, 20  
        price = UNLOCK + minutes * PER_MIN
        t.ended_at = now
        t.price_cents = price
        t.status = "completed"
        s.commit()
        vehicle_id = t.vehicle_id
    release_vehicle(vehicle_id, headers)
    try:
        call("POST", f"{PAYMENTS_URL}/v1/payments", payments_cb, retries=1, timeout=3,
             json={"trip_id": trip_id, "amount_cents": price},
             headers={**headers, "Idempotency-Key": f"trip-end-{trip_id}"})
    except Exception:
        pass
    return jsonify(trip_id=trip_id, status="completed",
                   price_cents=price, minutes=minutes), 200