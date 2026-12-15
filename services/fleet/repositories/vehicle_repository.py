"""Couche repositories : acces MongoDB a la collection vehicles."""
from config.database import vehicles as col

FIELDS = ("vehicle_id", "type", "status", "battery_pct", "current_station_id", "lat", "lng")


def find(query=None, skip=0, limit=60):
    q = query or {}
    return list(col.find(q).sort("vehicle_id", 1).skip(skip).limit(limit))


def count(query=None):
    return col.count_documents(query or {})


def find_one(vehicle_id):
    return col.find_one({"vehicle_id": vehicle_id})


def set_fields(vehicle_id, fields):
    col.update_one({"vehicle_id": vehicle_id}, {"$set": fields})
    return find_one(vehicle_id)


def reserve(vehicle_id):
    r = col.update_one({"vehicle_id": vehicle_id, "status": "available"},
                       {"$set": {"status": "in_use"}})
    return r.modified_count == 1


def release(vehicle_id):
    col.update_one({"vehicle_id": vehicle_id}, {"$set": {"status": "available"}})
