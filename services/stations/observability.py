"""Couche observabilite : instrumentation Prometheus (cours observabilite).

Compte chaque requete HTTP et mesure sa latence. Expose, via /metrics :
  - cityflow_http_requests_total{method,endpoint,status}
  - cityflow_http_request_seconds (histogramme de latence)
Les erreurs = les requetes dont le status est 4xx/5xx.
"""
import time
from flask import request
from prometheus_client import Counter, Histogram

REQUESTS = Counter("cityflow_http_requests_total", "Requetes HTTP",
                   ["method", "endpoint", "status"])
LATENCY = Histogram("cityflow_http_request_seconds", "Latence HTTP (s)",
                    ["method", "endpoint"])


def instrument(app):
    @app.before_request
    def _start():
        request._t0 = time.time()

    @app.after_request
    def _end(resp):
        try:
            ep = request.endpoint or request.path
            LATENCY.labels(request.method, ep).observe(time.time() - getattr(request, "_t0", time.time()))
            REQUESTS.labels(request.method, ep, resp.status_code).inc()
        except Exception:
            pass
        return resp
