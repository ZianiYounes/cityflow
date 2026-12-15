from pathlib import Path
from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parents[2] / ".env")
import os
from flask import Flask, request, jsonify
from sqlalchemy import select
from prometheus_client import make_wsgi_app
from werkzeug.middleware.dispatcher import DispatcherMiddleware

from db import SessionLocal
from models import Station, Zone
from security import require_role

app = Flask(__name__)
from flask_cors import CORS
CORS(app)
app.wsgi_app = DispatcherMiddleware(app.wsgi_app, {"/metrics": make_wsgi_app()})


def _st(x):
    return {"id": x.id, "name": x.name, "lat": x.lat, "lng": x.lng, "capacity": x.capacity}


@app.get("/health")
def health():
    return jsonify(service="stations", status="ok")


@app.get("/v1/stations")
@require_role()  
def list_stations():
    with SessionLocal() as s:
        rows = s.execute(select(Station).order_by(Station.id)).scalars().all()
        return jsonify([_st(x) for x in rows])

@app.get("/v1/stations/<int:station_id>")
@require_role()
def get_station(station_id):
    with SessionLocal() as s:
        x = s.get(Station, station_id)
        if not x:
            return jsonify(error="not found"), 404
        return jsonify(_st(x))
@app.post("/v1/stations")
@require_role("admin", "fleet_manager") 
def create_station():
    d = request.get_json(silent=True) or {}
    for f in ("name", "lat", "lng", "capacity"):
        if d.get(f) is None:
            return jsonify(error=f"{f} required"), 400
    with SessionLocal() as s:
        x = Station(name=d["name"], lat=float(d["lat"]), lng=float(d["lng"]),
                    capacity=int(d["capacity"]))
        s.add(x)
        s.commit()
        return jsonify(_st(x)), 201

@app.get("/v1/zones")
@require_role()
def list_zones():
    with SessionLocal() as s:
        rows = s.execute(select(Zone).order_by(Zone.id)).scalars().all()
        return jsonify([{"id": z.id, "name": z.name, "area": z.area} for z in rows])







if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "8004")))
