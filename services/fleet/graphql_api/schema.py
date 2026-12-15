"""Couche GraphQL (cours 4) : schema + resolveurs de la flotte (graphql-core)."""
from graphql import (
    GraphQLSchema, GraphQLObjectType, GraphQLField, GraphQLArgument,
    GraphQLString, GraphQLInt, GraphQLFloat, GraphQLList, GraphQLNonNull,
)
from repositories import vehicle_repository as repo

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
    return repo.find({"status": status} if status else {}, 0, 1000)


def r_vehicle(root, info, vehicleId):
    return repo.find_one(vehicleId)


def r_update(root, info, vehicleId, status=None, batteryPct=None):
    upd = {}
    if status is not None:
        upd["status"] = status
    if batteryPct is not None:
        upd["battery_pct"] = batteryPct
    return repo.set_fields(vehicleId, upd) if upd else repo.find_one(vehicleId)


QueryType = GraphQLObjectType("Query", {
    "vehicles": GraphQLField(GraphQLList(VehicleType),
        args={"status": GraphQLArgument(GraphQLString)}, resolve=r_vehicles),
    "vehicle": GraphQLField(VehicleType,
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
