"""Resilience simple pour les appels inter-services : retry + circuit breaker.

Usage dans trips (voir le message) :
    from resilience import CircuitBreaker, call
    payments_cb = CircuitBreaker()
    r = call("POST", url, payments_cb, retries=2, timeout=3, json=..., headers=...)
"""
import time
import requests


class CircuitBreaker:
    def __init__(self, fail_max=3, reset_after=15):
        self.fail_max = fail_max
        self.reset_after = reset_after
        self.fails = 0
        self.opened_at = 0.0

    def allow(self):
        if self.fails < self.fail_max:
            return True
        # ouvert : on ne retente qu'apres reset_after (etat half-open)
        if time.time() - self.opened_at > self.reset_after:
            self.fails = 0
            return True
        return False

    def on_success(self):
        self.fails = 0

    def on_failure(self):
        self.fails += 1
        if self.fails >= self.fail_max:
            self.opened_at = time.time()


def call(method, url, breaker, retries=2, timeout=3, **kwargs):
    if not breaker.allow():
        raise RuntimeError("circuit_open")
    last = None
    for attempt in range(retries + 1):
        try:
            r = requests.request(method, url, timeout=timeout, **kwargs)
            breaker.on_success()
            return r
        except requests.RequestException as exc:
            last = exc
            time.sleep(0.2 * (attempt + 1))
    breaker.on_failure()
    raise last
