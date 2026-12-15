"""Couche repositories : acces base pour les stations et zones."""
from sqlalchemy import select
from models import Station, Zone


def all_stations(session):
    return session.execute(select(Station).order_by(Station.id)).scalars().all()


def get(session, station_id):
    return session.get(Station, station_id)


def create(session, name, lat, lng, capacity):
    x = Station(name=name, lat=lat, lng=lng, capacity=capacity)
    session.add(x)
    session.commit()
    return x


def all_zones(session):
    return session.execute(select(Zone).order_by(Zone.id)).scalars().all()
