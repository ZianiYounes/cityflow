# Service TRIPS -- creation de trajet (Saga) + fin de trajet
# TODO -- a ecrire a la main :
#   - app = Flask + CORS + /metrics ; URLs FLEET_URL, PAYMENTS_URL
#   - POST /v1/trips : SAGA = reserver (fleet) -> check fraude gRPC -> creer trajet -> encaisser (payments, retry+circuit breaker) -> sinon COMPENSATION (liberer + annuler)
#   - POST /v1/trips/<id>/end : calcul prix (deblocage + duree), liberer le vehicule, encaisser le solde (idempotent)
#   - GET /v1/trips (liste), GET /v1/trips/<id> avec _links HATEOAS
#   - GET /v1/trips/stats (admin/analyst) : total, revenue, par statut, par semaine
#   - POST /v1/trips/loadtest (admin) : injecter N trajets
#   - GET /health, /health/live, /health/ready
