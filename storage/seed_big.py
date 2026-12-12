"""CityFlow -- Simulateur de donnees massif (demo de robustesse). [Dev A + B]

Insere des CENTAINES DE MILLIERS de lignes pour prouver que la plateforme tient
la charge : comptes de test par role, flotte MongoDB, trajets et paiements PostgreSQL.

Lancer (PostgreSQL + MongoDB demarres) :
  pip install psycopg2-binary pymongo passlib[bcrypt] python-dotenv
  python storage/seed_big.py

Volumes (surchargeables par variables d'env) :
  N_TRIPS=200000  N_VEHICLES=50000  N_USERS=1000
Mettre N_TRIPS=1000000 pour un million de trajets.
"""
import os
import random
import datetime
from pathlib import Path
from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parents[1] / ".env")

import psycopg2
from psycopg2.extras import execute_values
from passlib.context import CryptContext

PG_DSN = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5433/cityflow")
PG_DSN = PG_DSN.replace("postgresql+psycopg2://", "postgresql://")
MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017/cityflow")

N_TRIPS = int(os.getenv("N_TRIPS", "200000"))
N_VEHICLES = int(os.getenv("N_VEHICLES", "50000"))
N_USERS = int(os.getenv("N_USERS", "1000"))
N_STATIONS = int(os.getenv("N_STATIONS", "300"))
BATCH = 10000

# Bornes reparties dans Paris (bbox approximative)
PARIS = {"lat": (48.815, 48.902), "lng": (2.255, 2.415)}

pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")
TEST_PASSWORD = "test1234"

# Comptes de test nommes (1 par role metier) -- mot de passe : test1234
ROLE_ACCOUNTS = [
    ("fleet@cityflow.local", "fleet_manager"),
    ("analyst@cityflow.local", "analyst"),
    ("ops@cityflow.local", "ops"),
    ("user@cityflow.local", None),          # usager simple (peut creer des trajets)
]
STATUSES = ["finished", "finished", "finished", "ongoing", "cancelled"]


def seed_users(conn):
    hash_shared = pwd.hash(TEST_PASSWORD)      # un seul hash reutilise (rapide)
    cur = conn.cursor()
    cur.execute("SELECT id, name FROM auth.roles")
    role_id = {name: rid for rid, name in cur.fetchall()}

    # 1. comptes nommes par role
    for email, role in ROLE_ACCOUNTS:
        cur.execute(
            "INSERT INTO auth.users (email, password_hash) VALUES (%s, %s) "
            "ON CONFLICT (email) DO NOTHING", (email, hash_shared))
        cur.execute("SELECT id FROM auth.users WHERE email=%s", (email,))
        uid = cur.fetchone()[0]
        if role and role in role_id:
            cur.execute(
                "INSERT INTO auth.user_roles (user_id, role_id) VALUES (%s, %s) "
                "ON CONFLICT DO NOTHING", (uid, role_id[role]))

    # 2. N usagers de masse
    rows = [(f"user{i}@cityflow.local", hash_shared) for i in range(1, N_USERS + 1)]
    execute_values(cur,
        "INSERT INTO auth.users (email, password_hash) VALUES %s ON CONFLICT (email) DO NOTHING",
        rows, page_size=5000)
    conn.commit()
    cur.execute("SELECT count(*) FROM auth.users")
    print(f"[seed] utilisateurs : {cur.fetchone()[0]} au total", flush=True)


def seed_stations(conn):
    cur = conn.cursor()
    cur.execute("SELECT count(*) FROM stations.stations")
    if cur.fetchone()[0] >= N_STATIONS:
        print(f"[seed] bornes : deja {N_STATIONS}+ presentes", flush=True)
        return
    rows = []
    for i in range(1, N_STATIONS + 1):
        rows.append((
            f"Borne {i:03d}",
            round(random.uniform(*PARIS["lat"]), 5),
            round(random.uniform(*PARIS["lng"]), 5),
            random.choice([15, 20, 25, 30, 35, 40]),
        ))
    execute_values(cur,
        "INSERT INTO stations.stations (name, lat, lng, capacity) VALUES %s", rows, page_size=5000)
    conn.commit()
    cur.execute("SELECT count(*) FROM stations.stations")
    print(f"[seed] bornes : {cur.fetchone()[0]} au total", flush=True)


def seed_trips_payments(conn):
    cur = conn.cursor()
    cur.execute("SELECT max(id) FROM auth.users")
    max_user = cur.fetchone()[0] or 1
    cur.execute("SELECT max(id) FROM stations.stations")
    max_station = cur.fetchone()[0] or 5
    now = datetime.datetime.now(datetime.timezone.utc)

    print(f"[seed] insertion de {N_TRIPS} trajets + paiements...", flush=True)
    done = 0
    while done < N_TRIPS:
        n = min(BATCH, N_TRIPS - done)
        trips = []
        for _ in range(n):
            status = random.choice(STATUSES)
            started = now - datetime.timedelta(
                days=random.randint(0, 83), minutes=random.randint(0, 1440))
            price = random.randint(150, 1200)
            trips.append((
                random.randint(1, max_user), random.randint(1, N_VEHICLES + 5),
                random.randint(1, max_station), started, price, status))
        ids = execute_values(cur,
            "INSERT INTO trips.trips (user_id, vehicle_id, start_station_id, "
            "started_at, price_cents, status) VALUES %s RETURNING id, price_cents, status",
            trips, page_size=5000, fetch=True)
        # paiement capture pour les trajets non annules
        pays = [(tid, price, "captured") for tid, price, st in ids if st != "cancelled"]
        if pays:
            execute_values(cur,
                "INSERT INTO payments.payments (trip_id, amount_cents, status) VALUES %s",
                pays, page_size=5000)
        conn.commit()
        done += n
        print(f"  {done}/{N_TRIPS} trajets", flush=True)
    print("[seed] trajets + paiements OK", flush=True)


def seed_vehicles():
    from pymongo import MongoClient
    db = MongoClient(MONGO_URL).get_default_database()
    col = db.vehicles
    types = ["bike", "scooter", "car"]
    statuses = ["available", "in_use", "maintenance", "low_battery", "fault"]
    zones_lat = [48.8532, 48.8580, 48.8674, 48.8483, 48.8449]
    zones_lng = [2.3692, 2.3470, 2.3636, 2.3958, 2.3735]

    col.delete_many({})   # flotte remise a zero (donnees de demo coherentes)
    print(f"[seed] insertion de {N_VEHICLES} vehicules dans MongoDB...", flush=True)

    def status_for(battery):
        # statut coherent avec la batterie
        if battery < 15:
            return random.choice(["low_battery", "low_battery", "fault"])
        r = random.random()
        if r < 0.04:
            return "fault"
        if r < 0.10:
            return "maintenance"
        if r < 0.45:
            return "in_use"
        return "available"

    done = 0
    while done < N_VEHICLES:
        n = min(BATCH, N_VEHICLES - done)
        docs = []
        for i in range(done + 1, done + 1 + n):
            z = random.randint(0, 4)
            battery = random.randint(0, 100)
            docs.append({
                "vehicle_id": i, "type": random.choice(types),
                "status": status_for(battery),
                "battery_pct": battery,
                "current_station_id": random.randint(1, 5),
                "lat": zones_lat[z] + random.uniform(-0.01, 0.01),
                "lng": zones_lng[z] + random.uniform(-0.01, 0.01),
            })
        col.insert_many(docs, ordered=False)
        done += n
        print(f"  {done}/{N_VEHICLES} vehicules", flush=True)
    print(f"[seed] flotte : {col.count_documents({})} vehicules au total", flush=True)


def main():
    # Usage : python seed_big.py [all|vehicles|trips|users|stations]
    import sys
    what = sys.argv[1] if len(sys.argv) > 1 else "all"

    if what == "vehicles":
        seed_vehicles()
        print("\n[seed] flotte regeneree (coherente).")
        return

    conn = psycopg2.connect(PG_DSN)
    if what in ("all", "users"):
        seed_users(conn)
    if what in ("all", "stations"):
        seed_stations(conn)
    if what in ("all", "trips"):
        seed_trips_payments(conn)
    conn.close()
    if what == "all":
        seed_vehicles()
    print("\n[seed] TERMINE.")
    print("Comptes de test (mot de passe : test1234) :")
    print("  admin@cityflow.local / admin")
    for email, role in ROLE_ACCOUNTS:
        print(f"  {email} / test1234   ({role or 'usager'})")


if __name__ == "__main__":
    main()
