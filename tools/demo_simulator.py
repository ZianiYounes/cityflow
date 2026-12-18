"""Simulateur de demo CityFlow (pool de vrais vehicules disponibles).

A lancer PENDANT la presentation : genere en continu de vrais trajets
(departs puis fins) via la vraie Saga du service trips.

Fonctionnement :
  - au demarrage, on recupere la liste des vehicules REELLEMENT disponibles
    (GET /v1/fleet?status=available) ;
  - chaque worker emprunte un vehicule distinct, lance le trajet (le vehicule
    passe in_use), attend une courte duree, termine le trajet (le vehicule est
    libere), puis le remet dans le pool.
  Resultat : pas de 409 "vehicle not available", et un defile regulier de
  trajets qui demarrent et se terminent.

Usage (PowerShell, services deja lances) :
    python tools\\demo_simulator.py
    python tools\\demo_simulator.py --workers 10 --duration 1.2

  --workers : trajets en cours simultanes (defaut 6). Limite aussi par le nombre
              de vehicules disponibles trouves au demarrage.
  --duration: duree moyenne d'un trajet avant la fin (defaut 1.2 s).

Ctrl+C pour arreter.
"""
import os
import sys
import time
import queue
import random
import argparse
import threading

import requests

AUTH = os.getenv("AUTH_URL", "http://localhost:8000")
TRIPS = os.getenv("TRIPS_URL", "http://localhost:8002")
FLEET = os.getenv("FLEET_URL", "http://localhost:8005")

EMAIL = os.getenv("DEMO_EMAIL", "user@cityflow.local")
PASSWORD = os.getenv("DEMO_PASSWORD", "test1234")

G, Y, R, B, DIM, OFF = "\033[92m", "\033[93m", "\033[91m", "\033[96m", "\033[2m", "\033[0m"

_lock = threading.Lock()
started = 0
ended = 0
refused = 0
errors = 0
other = 0
ongoing = 0
_first_other_shown = False

pool = queue.Queue()   # vehicules disponibles : dicts {"id": int, "station": int}


def login():
    r = requests.post(f"{AUTH}/v1/auth/login",
                      json={"email": EMAIL, "password": PASSWORD}, timeout=5)
    r.raise_for_status()
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def fetch_available(headers):
    """Recupere les vehicules disponibles (pagine). Retourne une liste de dicts."""
    out, skip, limit = [], 0, 1000
    while True:
        r = requests.get(f"{FLEET}/v1/fleet",
                         params={"status": "available", "skip": skip, "limit": limit},
                         headers=headers, timeout=10)
        r.raise_for_status()
        data = r.json()
        items = data.get("items", data if isinstance(data, list) else [])
        for v in items:
            vid = v.get("vehicle_id")
            if vid is not None:
                out.append({"id": vid, "station": v.get("current_station_id") or random.randint(1, 60)})
        if len(items) < limit:
            break
        skip += limit
        if skip > 20000:
            break
    return out


def _start(headers, v):
    """Demarre un trajet pour le vehicule v. Retourne l'id du trajet ou None."""
    global started, refused, errors, other, _first_other_shown
    cents = random.randint(120, 1500)   # ~1.20 a 15.00 EUR
    try:
        r = requests.post(f"{TRIPS}/v1/trips", headers=headers,
                          json={"vehicle_id": v["id"], "start_station_id": v["station"],
                                "amount_cents": cents}, timeout=10)
        body = r.json() if r.content else {}
        if r.status_code == 201 and body.get("status") == "ongoing" and body.get("trip_id"):
            with _lock:
                started += 1
            return body.get("trip_id")
        if r.status_code == 402:
            with _lock:
                refused += 1        # fraude/paiement refuse -> la Saga a deja libere le vehicule
        else:
            with _lock:
                other += 1
                show = not _first_other_shown
                _first_other_shown = True
            if show:
                print(f"{Y}INFO{OFF} reponse inattendue du service trips : "
                      f"HTTP {r.status_code} {str(body)[:160]}", flush=True)
        return None
    except requests.RequestException as e:
        with _lock:
            errors += 1
            show = errors == 1
        if show:
            print(f"{R}INFO{OFF} erreur reseau sur /v1/trips : {e}", flush=True)
        return None


def _end(headers, tid):
    global ended
    try:
        requests.post(f"{TRIPS}/v1/trips/{tid}/end", headers=headers, timeout=10)
        with _lock:
            ended += 1
    except requests.RequestException:
        pass


def worker_loop(headers, duration, stop):
    """Emprunte un vehicule, fait un trajet complet, le rend au pool. En boucle."""
    global ongoing
    while not stop.is_set():
        try:
            v = pool.get(timeout=0.5)
        except queue.Empty:
            continue
        tid = _start(headers, v)
        if not tid:
            pool.put(v)              # echec (402/409/erreur) : on rend le vehicule
            time.sleep(0.25)
            continue
        with _lock:
            ongoing += 1
        time.sleep(random.uniform(0.4, max(duration, 0.6) * 1.4))
        _end(headers, tid)           # libere le vehicule cote fleet
        with _lock:
            ongoing -= 1
        pool.put(v)                  # de nouveau disponible


def reporter(stop):
    last = 0
    while not stop.is_set():
        time.sleep(1.0)
        with _lock:
            s, e, rf, er, ot, on = started, ended, refused, errors, other, ongoing
        rate = s - last
        last = s
        t = time.strftime("%H:%M:%S")
        print(f"{DIM}{t}{OFF} {G}+{rate:>3}/s{OFF}  demarres {G}{s}{OFF}  "
              f"termines {B}{e}{OFF}  en cours {Y}{on}{OFF}  "
              f"refuses {rf}  autres {ot}  erreurs {er}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=6, help="trajets en cours simultanes")
    ap.add_argument("--duration", type=float, default=1.2, help="duree moyenne d'un trajet (s)")
    ap.add_argument("--rate", type=float, default=None, help=argparse.SUPPRESS)
    ap.add_argument("--max-ongoing", type=int, default=None, help=argparse.SUPPRESS)
    args = ap.parse_args()

    try:
        headers = login()
        print(f"{G}LOGIN{OFF} connecte en tant que {EMAIL}", flush=True)
    except Exception as e:
        print(f"{R}STOP{OFF} connexion impossible : {e}. Les services sont-ils lances ?", flush=True)
        sys.exit(1)

    try:
        vehicles = fetch_available(headers)
    except Exception as e:
        print(f"{R}STOP{OFF} impossible de lister la flotte ({FLEET}/v1/fleet) : {e}", flush=True)
        sys.exit(1)

    if not vehicles:
        print(f"{R}STOP{OFF} aucun vehicule 'available' dans la flotte. "
              f"Les anciens trajets ont laisse les vehicules en 'in_use'. "
              f"Relance le service fleet / recharge le seed Mongo pour les remettre a 'available'.",
              flush=True)
        sys.exit(1)

    for v in vehicles:
        pool.put(v)
    workers = min(max(args.workers, 1), len(vehicles))
    print(f"{G}FLOTTE{OFF} {len(vehicles)} vehicules disponibles -> {workers} trajets en parallele.",
          flush=True)
    print(f"{G}START{OFF} duree ~{args.duration}s par trajet. Ctrl+C pour arreter.\n", flush=True)

    stop = threading.Event()
    threads = [threading.Thread(target=reporter, args=(stop,), daemon=True)]
    for _ in range(workers):
        threads.append(threading.Thread(target=worker_loop,
                                        args=(headers, args.duration, stop), daemon=True))
    for th in threads:
        th.start()

    try:
        while True:
            time.sleep(0.5)
    except KeyboardInterrupt:
        print(f"\n{Y}ARRET{OFF} on termine les trajets en cours...", flush=True)
        stop.set()
        time.sleep(max(args.duration, 0.6) * 1.5 + 0.5)
        print(f"{G}OK{OFF} simulation arretee. Demarres {started}, termines {ended}.", flush=True)


if __name__ == "__main__":
    main()