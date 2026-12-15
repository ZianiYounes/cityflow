# Découpage des microservices en couches (conforme au cours)

Chaque service suit le même découpage que les slides du prof :

| Dossier            | Rôle (slide du prof)                                   |
|--------------------|--------------------------------------------------------|
| `routers/`         | reçoit la requête HTTP (REST), aucune logique métier   |
| `schemas/`         | DTO : ce que l'API reçoit et renvoie (jamais l'entité) |
| `services/`        | la logique métier et la **Saga**                       |
| `clients/`         | appelle les autres services (httpx/requests, gRPC)     |
| `repositories/`    | parle à la base de données                             |
| `models/`          | les entités (SQLAlchemy / documents)                   |
| `security/`        | JWT et rôles (RBAC)                                     |
| `config/`          | variables d'environnement, connexions (DB, cache)      |
| `app.py`           | point d'entrée : `create_app()`, métriques, sondes     |

## Le flux d'une requête (ex. créer un trajet)
`routers/trip_router.py` → `services/trip_service.py` (Saga : `clients/fleet_client`
réserve, `clients/fraud_client` vérifie, `clients/payments_client` encaisse,
`repositories/trip_repository` persiste) → `schemas/trip_schema` formate la réponse.

## Service par service
- **trips** = le `Commandes` du prof : seul service qui en appelle d'autres, porte la Saga + compensation.
- **auth** : JWT + rôles. **payments** : idempotence (Redis). **stations** : Postgres.
- **fleet** : MongoDB + GraphQL (`graphql_api/schema.py`).
- **ai** : assistant à règles + RAG (`services/rag_service.py`).
- **storage** : binaire dans MinIO (`clients/object_storage_client.py`), métadonnées en base (`repositories/file_repository.py`).
- **fraud** : serveur gRPC ; la logique est isolée dans `services/fraud_service.py`.

Contrats communs à la racine du projet (`docs/openapi`, `docs/graphql`), API en `/v1`,
prix en centimes, 1 Dockerfile par service, métriques Prometheus `/metrics`.
