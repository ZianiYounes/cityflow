"""Couche routers : endpoints REST des trajets (delegue a trip_service)."""
from flask import Blueprint, request, jsonify, g
from security import require_role
from services import trip_service

bp = Blueprint("trips", __name__)


@bp.post("/v1/trips")
@require_role()
def create_trip():
    d = request.get_json(silent=True) or {}
    if d.get("vehicle_id") is None or d.get("start_station_id") is None:
        return jsonify(error="vehicle_id and start_station_id required"), 400
    body, code = trip_service.create_trip(
        int(g.user_id), d["vehicle_id"], d["start_station_id"], d.get("amount_cents"))
    return jsonify(body), code


@bp.post("/v1/trips/<int:trip_id>/end")
@require_role()
def end_trip(trip_id):
    body, code = trip_service.end_trip(trip_id, int(g.user_id), g.roles)
    return jsonify(body), code


@bp.get("/v1/trips")
@require_role()
def list_trips():
    limit = min(int(request.args.get("limit", 100)), 500)
    return jsonify(trip_service.list_trips(limit))


@bp.get("/v1/trips/stats")
@require_role("admin", "analyst")
def stats():
    return jsonify(trip_service.stats())


@bp.post("/v1/trips/loadtest")
@require_role("admin")
def loadtest():
    n = min(int((request.get_json(silent=True) or {}).get("n", 500)), 5000)
    return jsonify(trip_service.loadtest(n)), 201


@bp.get("/v1/trips/<int:trip_id>")
@require_role()
def get_trip(trip_id):
    out = trip_service.get_trip(trip_id)
    if out is None:
        return jsonify(error="not found"), 404
    return jsonify(out)
