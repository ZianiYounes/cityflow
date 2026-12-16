import strawberry
from typing import Optional, List
from repositories import vehicle_repository as repo


@strawberry.type
class Vehicle:
    vehicle_id: int
    type: Optional[str]
    status: Optional[str]
    battery_pct: Optional[int]
    current_station_id: Optional[int]
    lat: Optional[float]
    lng: Optional[float]


def _to_vehicle(d) -> "Vehicle":
    return Vehicle(
        vehicle_id=d.get("vehicle_id"), type=d.get("type"), status=d.get("status"),
        battery_pct=d.get("battery_pct"), current_station_id=d.get("current_station_id"),
        lat=d.get("lat"), lng=d.get("lng"),
    )


@strawberry.type
class Query:
    @strawberry.field
    def vehicles(self, status: Optional[str] = None) -> List[Vehicle]:
        q = {"status": status} if status else {}
        return [_to_vehicle(d) for d in repo.find(q, 0, 1000)]

    @strawberry.field
    def vehicle(self, vehicle_id: int) -> Optional[Vehicle]:
        d = repo.find_one(vehicle_id)
        return _to_vehicle(d) if d else None


@strawberry.type
class Mutation:
    @strawberry.mutation
    def update_vehicle(self, vehicle_id: int, status: Optional[str] = None,
                       battery_pct: Optional[int] = None) -> Optional[Vehicle]:
        upd = {}
        if status is not None:
            upd["status"] = status
        if battery_pct is not None:
            upd["battery_pct"] = battery_pct
        d = repo.set_fields(vehicle_id, upd) if upd else repo.find_one(vehicle_id)
        return _to_vehicle(d) if d else None


schema = strawberry.Schema(query=Query, mutation=Mutation)