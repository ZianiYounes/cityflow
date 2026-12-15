"""Couche services : logique metier des stations."""
from config.database import SessionLocal
from repositories import station_repository as repo
from schemas.station_schema import station_out, zone_out


def list_stations():
    with SessionLocal() as s:
        return [station_out(x) for x in repo.all_stations(s)]


def get_station(station_id):
    with SessionLocal() as s:
        x = repo.get(s, station_id)
        return station_out(x) if x else None


def create_station(name, lat, lng, capacity):
    with SessionLocal() as s:
        return station_out(repo.create(s, name, float(lat), float(lng), int(capacity)))


def list_zones():
    with SessionLocal() as s:
        return [zone_out(z) for z in repo.all_zones(s)]
