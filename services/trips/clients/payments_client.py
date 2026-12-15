"""Couche clients : encaissement via le service payments (retry + circuit breaker)."""
from config import settings
from clients.resilience import CircuitBreaker, call

_breaker = CircuitBreaker()


def charge(trip_id, amount_cents, headers, retries=2):
    r = call("POST", f"{settings.PAYMENTS_URL}/v1/payments", _breaker,
             retries=retries, timeout=3,
             json={"trip_id": trip_id, "amount_cents": amount_cents},
             headers={**headers, "Idempotency-Key": f"trip-{trip_id}"})
    return r.status_code in (200, 201)


def charge_end(trip_id, amount_cents, headers):
    try:
        call("POST", f"{settings.PAYMENTS_URL}/v1/payments", _breaker, retries=1, timeout=3,
             json={"trip_id": trip_id, "amount_cents": amount_cents},
             headers={**headers, "Idempotency-Key": f"trip-end-{trip_id}"})
    except Exception:
        pass
