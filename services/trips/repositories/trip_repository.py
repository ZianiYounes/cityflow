"""Couche repositories : acces base pour les trajets."""
import random, datetime
from sqlalchemy import select, func, text
from models import Trip


def create(session, user_id, vehicle_id, start_station_id, price_cents, status="reserved"):
    t = Trip(user_id=user_id, vehicle_id=vehicle_id, start_station_id=start_station_id,
             price_cents=price_cents, status=status)
    session.add(t)
    session.commit()
    return t.id


def get(session, trip_id):
    return session.get(Trip, trip_id)


def set_status(session, trip_id, status):
    t = session.get(Trip, trip_id)
    if t:
        t.status = status
        session.commit()
    return t


def finish(session, trip_id, price_cents, ended_at):
    t = session.get(Trip, trip_id)
    t.ended_at = ended_at
    t.price_cents = price_cents
    t.status = "completed"
    session.commit()
    return t


def list_recent(session, limit):
    return session.execute(
        select(Trip).order_by(Trip.id.desc()).limit(limit)).scalars().all()


def stats(session):
    total = session.scalar(select(func.count()).select_from(Trip)) or 0
    revenue = session.scalar(
        select(func.coalesce(func.sum(Trip.price_cents), 0))
        .where(Trip.status != "cancelled")) or 0
    by_status = dict(session.execute(
        select(Trip.status, func.count()).group_by(Trip.status)).all())
    rows = session.execute(text(
        "SELECT to_char(date_trunc('week', started_at), 'IYYY-\"S\"IW') AS semaine, "
        "count(*) AS trajets, "
        "coalesce(sum(price_cents) FILTER (WHERE status <> 'cancelled'), 0) AS rev "
        "FROM trips.trips GROUP BY 1 ORDER BY 1 DESC LIMIT 12")).all()
    by_week = [{"semaine": r[0], "trajets": r[1], "revenue_cents": int(r[2])} for r in rows]
    return total, int(revenue), by_status, by_week


def bulk_insert(session, n):
    now = datetime.datetime.now(datetime.timezone.utc)
    statuses = ["completed"] * 8 + ["ongoing", "cancelled"]
    for _ in range(n):
        started = now - datetime.timedelta(
            days=random.randint(0, 70), minutes=random.randint(0, 1440))
        session.add(Trip(
            user_id=random.randint(1, 50), vehicle_id=random.randint(1, 300),
            start_station_id=random.randint(1, 60), price_cents=random.randint(150, 900),
            status=random.choice(statuses), started_at=started))
    session.commit()
