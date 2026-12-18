"""Benchmark d'optimisation : mesure AVANT / APRES index (point indispensable 8).

On prend une requete frequente (chercher les trajets d'un utilisateur). On la
mesure sans l'index, puis avec l'index idx_trips_user, grace a EXPLAIN ANALYZE.
Le script affiche les deux temps et le gain. Il remet l'index en place a la fin.

Prerequis : la base doit contenir beaucoup de trajets (seed_big + bouton pic de
charge du dashboard). Lancer depuis la racine du projet :
    python tools\\benchmark_optim.py
"""
import os
import re
import statistics
import psycopg2
from pathlib import Path


def database_url():
    # lit DATABASE_URL depuis .env, enleve le driver +psycopg2
    url = os.getenv("DATABASE_URL")
    if not url:
        env = Path(__file__).resolve().parents[1] / ".env"
        if env.exists():
            for line in env.read_text(encoding="utf-8").splitlines():
                if line.startswith("DATABASE_URL="):
                    url = line.split("=", 1)[1].strip()
    url = url or "postgresql://postgres:postgres@localhost:5433/cityflow"
    return url.replace("postgresql+psycopg2://", "postgresql://")


QUERY = "SELECT * FROM trips.trips WHERE user_id = %s"
RUNS = 7


def exec_ms(cur, user_id):
    """Renvoie le temps d'execution (ms) via EXPLAIN ANALYZE."""
    cur.execute("EXPLAIN (ANALYZE, TIMING ON, FORMAT TEXT) " + QUERY, (user_id,))
    text = "\n".join(r[0] for r in cur.fetchall())
    m = re.search(r"Execution Time:\s+([\d.]+) ms", text)
    scan = "Index Scan" if "Index Scan" in text else "Seq Scan"
    return float(m.group(1)) if m else None, scan


def measure(cur, user_id, label):
    times, scan = [], ""
    for _ in range(RUNS):
        ms, scan = exec_ms(cur, user_id)
        if ms is not None:
            times.append(ms)
    med = statistics.median(times) if times else float("nan")
    print(f"  {label:<22} {med:7.2f} ms   (plan : {scan})")
    return med


def main():
    conn = psycopg2.connect(database_url())
    conn.autocommit = True
    cur = conn.cursor()

    cur.execute("SELECT count(*) FROM trips.trips")
    total = cur.fetchone()[0]
    cur.execute("SELECT user_id FROM trips.trips GROUP BY user_id ORDER BY count(*) DESC LIMIT 1")
    row = cur.fetchone()
    if not row or total < 100:
        print("Pas assez de donnees. Lance seed_big puis le bouton 'pic de charge' du dashboard.")
        return
    user_id = row[0]
    print(f"Table trips.trips : {total} lignes. Requete testee : trajets du user {user_id}.\n")

    # 1) AVANT : sans index
    cur.execute("DROP INDEX IF EXISTS trips.idx_trips_user")
    cur.execute("ANALYZE trips.trips")
    before = measure(cur, user_id, "AVANT (sans index)")

    # 2) APRES : avec index
    cur.execute("CREATE INDEX IF NOT EXISTS idx_trips_user ON trips.trips(user_id)")
    cur.execute("ANALYZE trips.trips")
    after = measure(cur, user_id, "APRES (avec index)")

    print()
    if before and after and after > 0:
        print(f"  Gain : x{before / after:.1f}  ({before:.2f} ms -> {after:.2f} ms)")
    print("\nL'index reste en place. Reporte ces deux chiffres dans le rapport.")
    conn.close()


if __name__ == "__main__":
    main()
