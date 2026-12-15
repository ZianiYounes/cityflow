"""Couche schemas : DTO des trajets + liens HATEOAS (cours 4)."""
def trip_links(trip_id, status):
    links = {"self": {"href": f"/v1/trips/{trip_id}", "method": "GET"}}
    if status in ("reserved", "ongoing"):
        links["cancel"] = {"href": f"/v1/trips/{trip_id}/cancel", "method": "POST"}
        links["track"] = {"href": f"/v1/trips/{trip_id}/track", "method": "GET"}
    if status == "finished":
        links["receipt"] = {"href": f"/v1/files?kind=recu&trip={trip_id}", "method": "GET"}
    return links


def trip_row(t):
    return {"id": t.id, "user_id": t.user_id, "vehicle_id": t.vehicle_id,
            "start_station_id": t.start_station_id, "status": t.status,
            "price_cents": t.price_cents}


def trip_detail(t):
    return {"id": t.id, "user_id": t.user_id, "vehicle_id": t.vehicle_id,
            "status": t.status, "price_cents": t.price_cents,
            "_links": trip_links(t.id, t.status)}
