"""Couche schemas : DTO (ce que l'API renvoie)."""
def user_out(u):
    return {"id": u.id, "email": u.email}


def user_detail(u, roles):
    return {"id": u.id, "email": u.email, "is_active": u.is_active, "roles": roles}
