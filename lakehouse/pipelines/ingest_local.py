import os
import datetime
from pathlib import Path
from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parents[2] / ".env")

import pandas as pd
from deltalake import write_deltalake, DeltaTable

USE_S3 = os.getenv("LAKE_S3", "0") == "1"
BUCKET = os.getenv("LAKE_BUCKET", "cityflow")
ENDPOINT = os.getenv("MINIO_ENDPOINT", "localhost:9000")
ACCESS = os.getenv("MINIO_ROOT_USER", "minioadmin")
SECRET = os.getenv("MINIO_ROOT_PASSWORD", "minioadmin")


if USE_S3:
    STORAGE = {
        "AWS_ENDPOINT_URL": f"http://{ENDPOINT}", "AWS_ACCESS_KEY_ID":ACCESS,
        "AWS_SECRET_ACCESS_KEY": SECRET, "AWS_REGION": "us-east-1",
        "AWS_ALLOW_HTTP":"true", "AWS_S3_ALLOW_UNSAFE_RENAME": "true",
        "conditional_put": "etag",
    }
    ZONES = {z:f"s3://{BUCKET}/{z}" for z in ("raw", "staging", "curated", "consumption")}
else:
    STORAGE =None
    BASE = Path(__file__).resolve().parents[1] / "lake"
    BASE.mkdir(parents=True, exist_ok=True)
    ZONES = {z: str(BASE / z) for z in ("raw", "staging", "curated", "consumption")}


def sample_events():
    now = datetime.datetime.now(datetime.timezone.utc)
    zones = ["Bastille", "Chatelet", "Republique", "Nation", "Gare de Lyon"]
    return pd.DataFrame([
        {"vehicle_id": i, "type": ["bike", "scooter", "car"][i % 3],
         "zone": zones[i % 5], "battery_pct": max(0, 100 - i *7),
         "status": "ok" if i % 4 else "panne", "ts": now }
         for i in range (1, 21)
    ])


def write(zone, df, mode="overwrite"):
    write_deltalake(ZONES[zone], df, mode=mode, storage_options=STORAGE)


def read(zone):
    return DeltaTable(ZONES[zone], storage_options=STORAGE).to_pandas()


def main():
    cible = "minIO (S3)" if USE_S3 else f"disque local ({ZONES['raw'].rsplit('raw', 1)[0]})"
    print(f"[lake] cible : {cible}", flush=True)

    write("raw", sample_events(), mode="append")

    raw = read("raw")

    staging = raw.drop_duplicates(subset=["vehicle_id","ts"]).copy()
    staging["battery_pct"] = staging["battery_pct"].astype(int)
    staging["day"] = pd.to_datetime(staging["ts"]).dt.date.astype(str)
    write("staging", staging)

    curated =(
        staging.assign(panne=(staging["status"] == "panne").astype(int))
        .groupby(["zone", "day"], as_index=False)
        .agg(evenements=("vehicle_id", "count"),
             batterie_moyenne=("battery_pct", "mean"),
             pannes=("panne", "sum"))
    )
    write("curated", curated)

    consumption = curated.copy()
    consumption["batterie_moyenne"] = consumption["batterie_moyenne"].round(1)
    write("consumption", consumption)

    print("[lake] 4 zones ecrites (raw -> staging -> curated -> consumption)", flush=True)

    dt = DeltaTable(ZONES["raw"], storage_options=STORAGE)
    print(f"[lake] version actuelle de raw : {dt.version()}", flush=True)
    v0 = DeltaTable(ZONES["raw"], storage_options=STORAGE)
    v0.load_as_version(0)
    print(f"[lake] raw version 0 (time-travel) : {len(v0.to_pandas())} lignes", flush=True) 


if __name__ == "__main__":
    main()




