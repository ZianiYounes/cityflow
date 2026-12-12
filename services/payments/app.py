# Service PAYMENTS -- encaissement idempotent
# TODO -- a ecrire a la main :
#   - app = Flask + /metrics
#   - POST /v1/payments : enregistrer un paiement {trip_id, amount_cents}
#   - IDEMPOTENCE : lire l'en-tete Idempotency-Key, stocker/retrouver dans Redis -> si deja vu, renvoyer la meme reponse (idempotent:true) sans double debit
#   - GET /v1/payments (liste), GET /health
