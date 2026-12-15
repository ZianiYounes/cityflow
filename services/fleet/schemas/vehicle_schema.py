"""Couche schemas : projection d'un vehicule vers le DTO public."""
from repositories.vehicle_repository import FIELDS


def vehicle_out(d):
    return {k: d.get(k) for k in FIELDS}
