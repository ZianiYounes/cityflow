"""CityFlow -- Batch hebdomadaire (samedi) : Excel des nouveautes de la semaine. [Dev A]

Objectif (demande du prof) : chaque samedi, un fichier Excel est actualise avec
l'activite des 7 derniers jours. Lit la verite metier (PostgreSQL pour les trajets,
MongoDB pour la flotte), calcule des KPI, et ecrit un .xlsx multi-onglets.

Lancer :
  python lakehouse/pipelines/weekly_excel.py
  # ou planifie le samedi via cron / Task Scheduler Windows

Sortie : lakehouse/exports/cityflow_<annee>-S<semaine>.xlsx
"""
import os
import datetime
from pathlib import Path
from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parents[2] / ".env")

import pandas as pd
from sqlalchemy import create_engine, text

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+psycopg2://postgres:postgres@localhost:5433/cityflow")
MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017/cityflow")
OUT_DIR = Path(__file__).resolve().parents[1] / "exports"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def load_trips():
    """Trajets des 7 derniers jours depuis PostgreSQL."""
    try:
        eng = create_engine(DATABASE_URL, pool_pre_ping=True)
        q = text("""
            SELECT id, user_id, vehicle_id, start_station_id, status,
                   price_cents, started_at
            FROM trips.trips
            WHERE started_at >= now() - interval '7 days'
            ORDER BY started_at DESC
        """)
        return pd.read_sql(q, eng)
    except Exception as exc:
        print(f"[batch] trips indisponibles ({exc}) -> onglet vide", flush=True)
        return pd.DataFrame(columns=["id", "user_id", "vehicle_id", "start_station_id",
                                     "status", "price_cents", "started_at"])


def load_fleet():
    """Flotte depuis MongoDB."""
    try:
        from pymongo import MongoClient
        db = MongoClient(MONGO_URL, serverSelectionTimeoutMS=2000).get_default_database()
        rows = list(db.vehicles.find({}, {"_id": 0}))
        return pd.DataFrame(rows)
    except Exception as exc:
        print(f"[batch] flotte indisponible ({exc}) -> onglet vide", flush=True)
        return pd.DataFrame()


def build_summary(trips: pd.DataFrame, fleet: pd.DataFrame) -> pd.DataFrame:
    nb_trajets = len(trips)
    ca_eur = round(trips["price_cents"].fillna(0).sum() / 100, 2) if nb_trajets else 0.0
    annules = int((trips["status"] == "cancelled").sum()) if nb_trajets else 0
    nb_vehicules = len(fleet)
    return pd.DataFrame(
        [
            ("Periode", "7 derniers jours"),
            ("Trajets", nb_trajets),
            ("Chiffre d'affaires (EUR)", ca_eur),
            ("Trajets annules", annules),
            ("Vehicules en flotte", nb_vehicules),
            ("Genere le", datetime.datetime.now().strftime("%Y-%m-%d %H:%M")),
        ],
        columns=["Indicateur", "Valeur"],
    )


def main():
    trips = load_trips()
    fleet = load_fleet()
    summary = build_summary(trips, fleet)

    y, w, _ = datetime.date.today().isocalendar()
    out = OUT_DIR / f"cityflow_{y}-S{w:02d}.xlsx"

    with pd.ExcelWriter(out, engine="openpyxl") as xls:
        summary.to_excel(xls, sheet_name="Resume", index=False)
        trips.to_excel(xls, sheet_name="Trajets", index=False)
        fleet.to_excel(xls, sheet_name="Flotte", index=False)

    print(f"[batch] Excel ecrit : {out}", flush=True)


if __name__ == "__main__":
    main()
