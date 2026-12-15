"""Couche schemas : DTO des paiements."""
def payment_out(p):
    return {"id": p.id, "trip_id": p.trip_id, "amount_cents": p.amount_cents, "status": p.status}


def payment_row(p):
    return {"id": p.id, "amount_cents": p.amount_cents, "status": p.status}
