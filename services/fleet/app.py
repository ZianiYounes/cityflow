from pathlib import Path
from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parents[2] / ".env")
import os
from flask import Flask, request, jsonify
from pymongo import MongoClient
from prometheus_client import make_wsgi_app
from werkzeug.middleware.dispatcher import DispatcherMiddleware
from graphql import (
    GraphQLSchema, GraphQLObjectType, GraphQLField, GraphQLArgument,
    GraphQLString, GraphQLInt, GraphQLFloat, GraphQLList, GraphQLNonNull, graphql_sync,
)

from security import require_role

MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017/cityflow")
db = MongoClient(MONGO_URL).get_default_database()
col = db.vehicles

VehicleType = GraphQLObjectType("Vehicle", {
    "vehicleId": GraphQLField(GraphQLInt, resolve=lambda o, i: o["vehicle_id"]),
    "type": GraphQLField(GraphQLString),
    "status": GraphQLField(GraphQLString),
    "batteryPct": GraphQLField(GraphQLInt, resolve=lambda o, i: o["battery_pct"]),
    "currentStationId": GraphQLField(GraphQLInt, resolve=lambda o, i: o.get("current_station_id")),
    "lat": GraphQLField(GraphQLFloat),
    "lng": GraphQLField(GraphQLFloat),
})


def r_vehicles(root, info, status=None):
    q = {"status": status} if status else {}
    return list(col.find(q).sort("vehicle_id", 1))


def r_vehicle(root, info, vehicleId):
    return col.find_one({"vehicle_id": vehicleId})


def r_update(root, info, vehicleId, status=None, batteryPct=None):
    upd = {}
    if status is not None:
        upd["status"] = status
    if batteryPct is not None:
        upd["battery_pct"] = batteryPct
    if upd:
        col.update_one({"vehicle_id": vehicleId}, {"$set": upd})
    return col.find_one({"vehicle_id": vehicleId})


QueryType = GraphQLObjectType("Query", {
    "vehicles": GraphQLField(
        GraphQLList(VehicleType),
        args={"status": GraphQLArgument(GraphQLString)}, resolve=r_vehicles),
    "vehicle": GraphQLField(
        VehicleType,
        args={"vehicleId": GraphQLArgument(GraphQLNonNull(GraphQLInt))}, resolve=r_vehicle),
})

MutationType = GraphQLObjectType("Mutation", {
    "updateVehicle": GraphQLField(VehicleType, args={
        "vehicleId": GraphQLArgument(GraphQLNonNull(GraphQLInt)),
        "status": GraphQLArgument(GraphQLString),
        "batteryPct": GraphQLArgument(GraphQLInt),
    }, resolve=r_update),
})

schema = GraphQLSchema(query=QueryType, mutation=MutationType)
app = Flask(__name__)
from flask_cors import CORS
CORS(app)
app.wsgi_app = DispatcherMiddleware(app.wsgi_app, {"/metrics": make_wsgi_app()})


@app.get("/health")
def health():
    return jsonify(service="fleet", status="ok")


@app.get("/health/live")
def live():
    return jsonify(status="alive")


@app.get("/health/ready")
def ready():
    try:
        db.command("ping") 
        return jsonify(status="ready")
    except Exception:
        return jsonify(status="not_ready"), 503


@app.post("/graphql")
def graphql_route():
    data = request.get_json(silent=True) or {}
    result = graphql_sync(schema, data.get("query", ""),
                          variable_values=data.get("variables"))
    out = {"data": result.data}
    if result.errors:
        out["errors"] = [str(e) for e in result.errors]
    return jsonify(out)

FIELDS = ("vehicle_id", "type", "status", "battery_pct", "current_station_id", "lat", "lng")

@app.get("/v1/fleet")
@require_role()
def list_vehicles():
    limit = min(int(request.args.get("limit", 60)), 1000)
    skip = int(request.args.get("skip", 0))
    q = {}
    if request.args.get("status"):
        q["status"] = request.args["status"]
    if request.args.get("type"):
        q["type"] = request.args["type"]
    total = col.count_documents(q)
    items = [{k: d.get(k) for k in FIELDS}
             for d in col.find(q).sort("vehicle_id", 1).skip(skip).limit(limit)]
    return jsonify(total=total, items=items)


@app.post("/v1/fleet/<int:vehicle_id>/repair")
@require_role("admin", "ops", "fleet_manager")
def repair(vehicle_id):
    col.update_one({"vehicle_id": vehicle_id},
                   {"$set": {"status": "available", "battery_pct": 100}})
    d = col.find_one({"vehicle_id": vehicle_id})
    if not d:
        return jsonify(error="not found"), 404
    return jsonify({k: d.get(k) for k in FIELDS})


@app.post("/v1/fleet/<int:vehicle_id>/reserve")
@require_role("service_account", "admin")
def reserve(vehicle_id):
    r = col.update_one(
        {"vehicle_id": vehicle_id, "status": "available"},
        {"$set": {"status": "in_use"}},
    )
    if r.modified_count == 1:
        return jsonify(vehicle_id=vehicle_id, status="in_use"), 200
    return jsonify(error="vehicle not available"), 409


@app.post("/v1/fleet/<int:vehicle_id>/release")
@require_role("service_account", "admin")
def release(vehicle_id):
    col.update_one({"vehicle_id": vehicle_id}, {"$set": {"status": "available"}})
    return jsonify(vehicle_id=vehicle_id, status="available"), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "8005")))
