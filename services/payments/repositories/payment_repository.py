"""Couche repositories : acces base pour les paiements."""
from sqlalchemy import select
from models import Payment


def create(session, trip_id, amount_cents, status):
    p = Payment(trip_id=trip_id, amount_cents=amount_cents, status=status)
    session.add(p)
    session.commit()
    return p


def get(session, payment_id):
    return session.get(Payment, payment_id)


def by_trip(session, trip_id):
    return session.execute(
        select(Payment).where(Payment.trip_id == trip_id)).scalars().all()
