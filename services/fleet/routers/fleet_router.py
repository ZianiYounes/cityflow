"""Couche routers : endpoints REST + GraphQL de la flotte."""
from flask import Blueprint, request, jsonify
from graphql import graphql_sync
from security import require_role
from services import fleet_service
from graphql_api.schema import schema

bp = Blueprint("fleet", __name__)


@bp.post("/graphql")
def graphql_route():
    data = request.get_json(silent=True) or {}
    result = graphql_sync(schema, data.get("query", ""), variable_values=data.get("variables"))
    out = {"data": result.data}
    if result.errors:
        out["errors"] = [str(e) for e in result.errors]
    return jsonify(out)


@bp.get("/v1/fleet")
@require_role()
def list_vehicles():
    return jsonify(fleet_service.list_vehicles(
        status=request.args.get("status"), vtype=request.args.get("type"),
        skip=int(request.args.get("skip", 0)),
        limit=min(int(request.args.get("limit", 60)), 1000)))


@bp.post("/v1/fleet/<int:vehicle_id>/repair")
@require_role("admin", "ops", "fleet_manager")
def repair(vehicle_id):
    out = fleet_service.repair(vehicle_id)
    if out is None:
        return jsonify(error="not found"), 404
    return jsonify(out)


@bp.post("/v1/fleet/<int:vehicle_id>/reserve")
@require_role("service_account", "admin")
def reserve(vehicle_id):
    if fleet_service.reserve(vehicle_id):
        return jsonify(vehicle_id=vehicle_id, status="in_use"), 200
    return jsonify(error="vehicle not available"), 409


@bp.post("/v1/fleet/<int:vehicle_id>/release")
@require_role("service_account", "admin")
def release(vehicle_id):
    fleet_service.release(vehicle_id)
    return jsonify(vehicle_id=vehicle_id, status="available"), 200
