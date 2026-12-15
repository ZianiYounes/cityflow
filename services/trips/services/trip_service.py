"""Couche services : la LOGIQUE METIER, dont la SAGA de creation d'un trajet.

Saga (cours 1/2) : reserver le vehicule -> controle fraude -> creer le trajet ->
encaisser. Si le paiement echoue, COMPENSATION : liberer le vehicule + annuler.
"""
import datetime
from config.database import SessionLocal
from config import settings
from security import create_token
from repositories import trip_repository as repo
from schemas.trip_schema import trip_row, trip_detail
from clients import fleet_client, payments_client
from clients.fraud_client import check_fraud


def _service_headers():
    # jeton technique (role service_account) pour appeler les autres services
    return {"Authorization": f"Bearer {create_token(0, ['service_account'])}"}


def create_trip(user_id, vehicle_id, start_station_id, amount=None):
    amount = settings.DEFAULT_PRICE_CENTS if amount is None else amount
    headers = _service_headers()

    # 1. reserver le vehicule
    if not fleet_client.reserve(vehicle_id, headers):
        return {"error": "vehicle not available"}, 409

    # 1bis. controle anti-fraude (gRPC)
    if not check_fraud(user_id, vehicle_id, amount):
        fleet_client.release(vehicle_id, headers)
        return {"error": "fraud_suspected", "status": "cancelled"}, 402

    # 2. creer le trajet (etat reserve)
    with SessionLocal() as s:
        trip_id = repo.create(s, user_id, vehicle_id, start_station_id, amount)

    # 3. encaisser le deblocage
    try:
        ok = payments_client.charge(trip_id, amount, headers)
    except Exception:
        ok = False

    # 3bis. compensation si echec
    if not ok:
        fleet_client.release(vehicle_id, headers)
        with SessionLocal() as s:
            repo.set_status(s, trip_id, "cancelled")
        return {"trip_id": trip_id, "status": "cancelled", "reason": "payment refused"}, 402

    with SessionLocal() as s:
        repo.set_status(s, trip_id, "ongoing")
    return {"trip_id": trip_id, "status": "ongoing"}, 201


def end_trip(trip_id, user_id, roles):
    headers = _service_headers()
    with SessionLocal() as s:
        t = repo.get(s, trip_id)
        if t is None:
            return {"error": "trip_not_found"}, 404
        if t.user_id != user_id and "admin" not in roles:
            return {"error": "forbidden"}, 403
        if t.status not in ("ongoing", "reserved"):
            return {"error": "trip_not_active", "status": t.status}, 409
        now = datetime.datetime.now(datetime.timezone.utc)
        started = t.started_at or now
        if started.tzinfo is None:
            started = started.replace(tzinfo=datetime.timezone.utc)
        minutes = max(0, round((now - started).total_seconds() / 60.0))
        price = 100 + minutes * 20  # 1,00 EUR deblocage + 0,20 EUR / min
        repo.finish(s, trip_id, price, now)
        vehicle_id = t.vehicle_id

    fleet_client.release(vehicle_id, headers)   # compensation / cloture
    payments_client.charge_end(trip_id, price, headers)
    return {"trip_id": trip_id, "status": "completed", "price_cents": price, "minutes": minutes}, 200


def list_trips(limit):
    with SessionLocal() as s:
        return [trip_row(t) for t in repo.list_recent(s, limit)]


def get_trip(trip_id):
    with SessionLocal() as s:
        t = repo.get(s, trip_id)
        return trip_detail(t) if t else None


def stats():
    with SessionLocal() as s:
        total, revenue, by_status, by_week = repo.stats(s)
    return {"total_trips": total, "revenue_cents": revenue,
            "by_status": by_status, "by_week": by_week}


def loadtest(n):
    with SessionLocal() as s:
        repo.bulk_insert(s, n)
    return {"inserted": n, "status": "ok"}
