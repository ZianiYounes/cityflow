"""Couche routers : endpoints REST des stations."""
from flask import Blueprint, request, jsonify
from security import require_role
from services import station_service

bp = Blueprint("stations", __name__)


@bp.get("/v1/stations")
@require_role()
def list_stations():
    return jsonify(station_service.list_stations())


@bp.get("/v1/stations/<int:station_id>")
@require_role()
def get_station(station_id):
    out = station_service.get_station(station_id)
    if out is None:
        return jsonify(error="not found"), 404
    return jsonify(out)


@bp.post("/v1/stations")
@require_role("admin", "fleet_manager")
def create_station():
    d = request.get_json(silent=True) or {}
    for f in ("name", "lat", "lng", "capacity"):
        if d.get(f) is None:
            return jsonify(error=f"{f} required"), 400
    return jsonify(station_service.create_station(d["name"], d["lat"], d["lng"], d["capacity"])), 201


@bp.get("/v1/zones")
@require_role()
def list_zones():
    return jsonify(station_service.list_zones())
