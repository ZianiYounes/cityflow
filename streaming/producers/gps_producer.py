import os
import json
import time
from collections import deque, defaultdict
from pathlib import Path
from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parents[2] / ".env")

from kafka import KafkaConsumer, KafkaProducer

KAFKA = os.getenv("KAFKA_BOOTSTRAP", "localhost:9092")
TOPIC_IN = os.getenv("TOPIC_STATUS", "vehicle.status")
TOPIC_OUT = os.getenv("TOPIC_ALERTS", "vehicle.alerts")
SEUIL_BATTERIE = int(os.getenv("SEUIL_BATTERIE", "15"))
SEUIL_ZONE = int(os.getenv("SEUIL_ZONE_TENSION", "5"))
FENETRE_S = 120

_zone_events = defaultdict(deque)


def zone_tension(zone, vid):
    now = time.time()
    dq = _zone_events[zone]
    dq.append((now, vid))
    while dq and now - dq[0][0] > FENETRE_S:
        dq.popleft()
    distinct = len({v for _, v in dq})
    return distinct if distinct >= SEUIL_ZONE else 0

def main():
    consumer = KafkaConsumer(
        TOPIC_IN, bootstrap_servers=KAFKA, auto_offset_reset="latest",
        value_deserializer=lambda b: json.loads(b.decode("utf-8")),
        group_id="cityflow-alerts",
    )
    producer = KafkaProducer(
        bootstrap_servers=KAFKA,
        value_serializer=lambda m: json.dumps(m).encode("utf-8")
    )
    print(f"[alerts] ecoute {KAFKA}/{TOPIC_IN} -> {TOPIC_OUT} (Ctrl+C pour arreter)", flush=True)

    for msg in consumer:
        v = msg.value
        alert = None
        if v.get("status") == "panne":
            alert ="PANNE"
        elif v.get("battery_pct",100) < SEUIL_BATTERIE:
            alert = "BATTERIE_FAIBLE"

        if alert:
            out = {"vehicle_id": v["vehicle_id"], "type": v.get("type"),
                   "zone": v.get("zone"),"battery_pct": v.get("battery_pct"),
                   "alert":alert, "ts": v.get("ts")}
            print(f"[{alert}] vehicule {v['vehicle_id']} ({v.get('zone')}), "
                  f"batterie {v.get('battery_pct')}%", flush=True)
            producer.send(TOPIC_OUT, out)

            n = zone_tension(v.get("zone"), v["vehicle_id"])
            if n:
                z = {"zone": v.get("zone"), "indispo": n,
                     "alert": "ZONE_TENSION", "ts": v.get("ts")}
                print(f" [ZONE_TENSION] {v.get('zone')} : {n} vehicules indisponibles", flush=True)
                producer.send(TOPIC_OUT, z)


if __name__ == "__main__":
    main()