"""Simulateur de demo CityFlow.

A lancer PENDANT la presentation : il se connecte a la plateforme et genere en
continu de l'activite reelle (reservations, trajets, paiements, fins de trajet)
en passant par la vraie Saga du service trips. Resultat : les KPIs du dashboard
admin bougent en direct devant le jury (trajets en cours, revenus, par statut).

Usage (PowerShell, services deja lances via run_all.ps1) :
    python tools\\demo_simulator.py
    python tools\\demo_simulator.py --rate 1.5 --max-ongoing 25

Ctrl+C pour arreter proprement.
"""
import os
import sys
import time
import random
import argparse
import requests

AUTH = os.getenv("AUTH_URL", "http://localhost:8000")
TRIPS = os.getenv("TRIPS_URL", "http://localhost:8002")
FLEET = os.getenv("FLEET_URL", "http://localhost:8005")

EMAIL = os.getenv("DEMO_EMAIL", "user@cityflow.local")
PASSWORD = os.getenv("DEMO_PASSWORD", "test1234")

# ANSI couleurs (fonctionne dans Windows Terminal / PowerShell recent)
G, Y, R, B, DIM, OFF = "\033[92m", "\033[93m", "\033[91m", "\033[96m", "\033[2m", "\033[0m"


def log(color, tag, msg):
    t = time.strftime("%H:%M:%S")
    print(f"{DIM}{t}{OFF} {color}{tag:<9}{OFF} {msg}", flush=True)


def login():
    r = requests.post(f"{AUTH}/v1/auth/login",
                      json={"email": EMAIL, "password": PASSWORD}, timeout=5)
    r.raise_for_status()
    token = r.json()["access_token"]
    log(G, "LOGIN", f"connecte en tant que {EMAIL}")
    return {"Authorization": f"Bearer {token}"}


def pick_vehicle(headers):
    """Prend un vehicule dispo via fleet, avec repli sur un id aleatoire."""
    try:
        r = requests.get(f"{FLEET}/v1/fleet", headers=headers,
                         params={"status": "available", "limit": 50}, timeout=4)
        if r.ok:
            data = r.json()
            items = data.get("items", data if isinstance(data, list) else [])
            if items:
                v = random.choice(items)
                return v.get("vehicle_id") or v.get("id") or random.randint(1, 300)
    except requests.RequestException:
        pass
    return random.randint(1, 300)


def start_trip(headers):
    vid = pick_vehicle(headers)
    station = random.randint(1, 60)
    try:
        r = requests.post(f"{TRIPS}/v1/trips", headers=headers,
                          json={"vehicle_id": vid, "start_station_id": station,
                                "amount_cents": 100}, timeout=6)
        body = r.json() if r.content else {}
        if r.status_code == 201 and body.get("status") == "ongoing":
            tid = body.get("trip_id")
            log(G, "DEPART", f"trajet #{tid} demarre (vehicule {vid}, station {station})")
            return tid
        if r.status_code == 402:
            log(Y, "REFUS", f"paiement/fraude refuse (vehicule {vid}) -> Saga compense")
        else:
            log(Y, "INFO", f"reponse {r.status_code} : {body}")
    except requests.RequestException as e:
        log(R, "ERREUR", f"trips injoignable : {e}")
    return None


def end_trip(headers, tid):
    try:
        r = requests.post(f"{TRIPS}/v1/trips/{tid}/end", headers=headers, timeout=6)
        if r.ok:
            price = r.json().get("price_cents", 0) / 100
            log(B, "FIN", f"trajet #{tid} termine, encaisse {price:.2f} EUR")
            return True
    except requests.RequestException:
        pass
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rate", type=float, default=1.0,
                    help="actions par seconde (defaut 1.0)")
    ap.add_argument("--max-ongoing", type=int, default=20,
                    help="nombre max de trajets en cours (defaut 20)")
    args = ap.parse_args()

    try:
        headers = login()
    except Exception as e:
        log(R, "STOP", f"connexion impossible : {e}. Les services sont-ils lances ?")
        sys.exit(1)

    ongoing = []
    delay = 1.0 / max(args.rate, 0.1)
    log(G, "START", f"simulation lancee (~{args.rate}/s). Ctrl+C pour arreter.")
    try:
        while True:
            # Si beaucoup de trajets en cours, on en termine ; sinon on en demarre.
            if ongoing and (len(ongoing) >= args.max_ongoing or random.random() < 0.4):
                tid = ongoing.pop(random.randrange(len(ongoing)))
                end_trip(headers, tid)
            else:
                tid = start_trip(headers)
                if tid:
                    ongoing.append(tid)
            time.sleep(delay * random.uniform(0.5, 1.5))
    except KeyboardInterrupt:
        log(Y, "ARRET", f"fin ; je cloture {len(ongoing)} trajet(s) en cours...")
        for tid in ongoing:
            end_trip(headers, tid)
        log(G, "OK", "simulation arretee proprement.")


if __name__ == "__main__":
    main()
