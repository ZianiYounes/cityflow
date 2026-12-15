"""Couche config : connexion MongoDB (la flotte est un document store)."""
from pymongo import MongoClient
from config import settings

_db = MongoClient(settings.MONGO_URL).get_default_database()
vehicles = _db.vehicles


def ping():
    _db.command("ping")
