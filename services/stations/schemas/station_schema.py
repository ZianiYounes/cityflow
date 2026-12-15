"""Couche schemas : DTO des stations et zones."""
def station_out(x):
    return {"id": x.id, "name": x.name, "lat": x.lat, "lng": x.lng, "capacity": x.capacity}


def zone_out(z):
    return {"id": z.id, "name": z.name, "area": z.area}
