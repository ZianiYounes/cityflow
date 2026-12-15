"""Couche routers : endpoints REST des paiements."""
from flask import Blueprint, request, jsonify
from security import require_role
from services import payment_service

bp = Blueprint("payments", __name__)


@bp.post("/v1/payments")
@require_role("service_account", "admin")
def create_payment():
    d = request.get_json(silent=True) or {}
    if d.get("trip_id") is None or d.get("amount_cents") is None:
        return jsonify(error="trip_id and amount_cents required"), 400
    out, code = payment_service.create_payment(
        d["trip_id"], d["amount_cents"], request.headers.get("Idempotency-Key"))
    return jsonify(out), code


@bp.get("/v1/payments/trip/<int:trip_id>")
@require_role("analyst", "admin", "service_account")
def get_by_trip(trip_id):
    return jsonify(payment_service.get_by_trip(trip_id))
