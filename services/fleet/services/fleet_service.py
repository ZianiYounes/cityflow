"""Couche services : logique metier de la flotte."""
from repositories import vehicle_repository as repo
from schemas.vehicle_schema import vehicle_out


def list_vehicles(status=None, vtype=None, skip=0, limit=60):
    q = {}
    if status:
        q["status"] = status
    if vtype:
        q["type"] = vtype
    total = repo.count(q)
    items = [vehicle_out(d) for d in repo.find(q, skip, limit)]
    return {"total": total, "items": items}


def reserve(vehicle_id):
    return repo.reserve(vehicle_id)


def release(vehicle_id):
    repo.release(vehicle_id)


def repair(vehicle_id):
    d = repo.set_fields(vehicle_id, {"status": "available", "battery_pct": 100})
    return vehicle_out(d) if d else None
