# CityFlow

Plateforme de mobilite partagee temps reel (velos, trottinettes, voitures),
augmentee par l'IA. Projet de Master, en binome.

## Demarrage rapide

```bash
cp .env.example .env          # ajuste les secrets
docker compose up -d postgres mongo redis kafka minio   # l'infra d'abord
# les bases se creent toutes seules (scripts dans storage/)
docker compose up --build     # + les services + la gateway
```

- Gateway : http://localhost:8080
- MinIO console : http://localhost:9001  (minioadmin / minioadmin)
- Postgres : localhost:5432 (base cityflow)  |  Mongo : localhost:27017

## Structure

- `services/` : les 6 microservices Flask (auth, trips, payments, stations, fleet, ai)
- `gateway/` : NGINX (point d'entree unique, JWT)
- `streaming/` : producers Kafka + jobs Spark (alertes temps reel)
- `lakehouse/` : MinIO + Delta + batch Excel du samedi
- `frontend/` : dashboard React + carte
- `mobile/` : app Flutter (option)
- `storage/` : scripts d'init PostgreSQL et MongoDB
- `observability/` : Prometheus + Grafana
- `tests/` : pytest
- `docs/adr/` : les decisions d'architecture

## Equipe
- A : auth, trips, payments, ai, gateway, front
- B : fleet, stations, streaming, lakehouse, observability
