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

app = Flask(__name__)
app.wsgi_app = DispatcherMiddleware(app.wsgi_app, {"/metrics": make_wsgi_app()})
from flask_cors import CORS  # autorise l'app web/mobile a appeler l'API
CORS(app)
FLEET_URL = os.getenv("FLEET_URL", "http://localhost:8005")
PAYMENTS_URL = os.getenv("PAYMENTS_URL", "http://localhost:8003")
DEFAULT_PRICE = int(os.getenv("DEFAULT_PRICE_CENTS", "250"))

# Circuit breaker + retry pour l'appel au service payments (voir resilience.py)
payments_cb = CircuitBreaker()


def service_headers():
    # jeton technique (role service_account) pour appeler les autres services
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

    # 1. reserver le vehicule
    if not reserve_vehicle(vehicle_id, headers):
        return jsonify(error="vehicle not available"), 409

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
    import time
    import random
    n = min(int(request.args.get("n", 500)), 5000)
    t0 = time.perf_counter()
    with SessionLocal() as s:
        s.bulk_save_objects([
            Trip(user_id=random.randint(1, 100), vehicle_id=random.randint(1, 1000),
                 start_station_id=random.randint(1, 300),
                 price_cents=random.randint(150, 1200),
                 status=random.choice(["finished", "finished", "ongoing", "cancelled"]))
            for _ in range(n)
        ])
        s.commit()
    ms = int((time.perf_counter() - t0) * 1000)
    return jsonify(created=n, ms=ms)


@app.get("/v1/trips/<int:trip_id>")
@require_role()
def get_trip(trip_id):
    with SessionLocal() as s:
        t = s.get(Trip, trip_id)
        if not t:
            return jsonify(error="not found"), 404
        return jsonify(id=t.id, user_id=t.user_id, vehicle_id=t.vehicle_id,
                       status=t.status, price_cents=t.price_cents)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "8002")))