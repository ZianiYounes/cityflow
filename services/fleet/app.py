# Service FLEET -- flotte de vehicules (MongoDB) + GraphQL
# TODO -- a ecrire a la main :
#   - app = Flask + CORS + /metrics ; connexion MongoDB
#   - GET /v1/fleet : liste paginee {total, items} (filtres type/statut)
#   - POST /v1/fleet/<id>/reserve et /release (appeles par la Saga de trips)
#   - POST /graphql : schema GraphQL (graphql-core) pour interroger la flotte
#   - GET /health, /health/live, /health/ready (db.command('ping'))
