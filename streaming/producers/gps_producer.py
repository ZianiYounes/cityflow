import os
import json
import time
import random
import datetime
from pathlib import Path
from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parents[2] / ".env")

from kafka import KafkaProducer

KAFKA = os.getenv("KAFKA_BOOTSTRAP", "localhost:9092")
TOPIC = os.getenv("TOPIC_STATUS", "vehicle.status")
NB = int(os.getenv("NB_VEHICULES", "20"))
TICK = float(os.getenv("TICK_SECONDS", "1"))

ZONES = ["Bastille", "Chatelet", "Republique", "Nation", "Gare de Lyon"]
TYPES = ["bike", "scooter", "car"]
# centres approximatifs des zones (lat, lng) a Paris
CENTERS = {
    "Bastille": (48.8532, 2.3692), "Chatelet": (48.8580, 2.3470),
    "Republique": (48.8674, 2.3636), "Nation": (48.8483, 2.3958),
    "Gare de Lyon": (48.8449, 2.3735),
}


def init_fleet():
    fleet = []
    for vid in range(1, NB + 1):
        zone = random.choice(ZONES)
        lat, lng = CENTERS[zone]
        fleet.append({
            "vehicle_id": vid,
            "type": random.choice(TYPES),
            "zone": zone,
            "lat": lat + random.uniform(-0.004, 0.004),
            "lng": lng + random.uniform(-0.004, 0.004),
            "battery_pct": random.randint(40, 100),
            "status": "ok",
        })
    return fleet


def step(v):
    v["lat"] += random.uniform(-0.0008, 0.0008)
    v["lng"] += random.uniform(-0.0008, 0.0008)
    v["battery_pct"] = max(0, v["battery_pct"] - random.choice([0, 0, 1, 2]))
    if v["status"] == "ok" and random.random() < 0.01:
        v["status"] = "panne"
    if v["battery_pct"] <= 5 and random.random() < 0.3:
        v["status"] = "recharge"
    return v 


def main():
    producer = KafkaProducer(
        bootstrap_servers=KAFKA,
        value_serializer=lambda m: json.dumps(m).encode("utf-8"),
        key_serializer=lambda k: str(k).encode("utf-8"),
    )
    fleet = init_fleet()
    print(f"[producer] {NB} vehicules -> {KAFKA} / {TOPIC} (Ctrl+C pour arreter)", flush=True)
    try:
        while True:
            for v in fleet:
                step(v)
                msg = dict(v, ts=datetime.datetime.now(datetime.timezone.utc).isoformat())
                producer.send(TOPIC, key=v["vehicle_id"], value=msg)
            producer.flush()
            time.sleep(TICK)
    except KeyboardInterrupt:
        print("\n[producer] arret.", flush=True)
    finally:
        producer.close()


if __name__ == "__main__":
    main()