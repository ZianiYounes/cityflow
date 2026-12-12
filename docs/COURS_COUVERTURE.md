# Couverture des 4 cours par CityFlow

## Cours 1 - Plateformes data & architectures modernes
- 5V : Volume (simulateur `seed_big`, centaines de milliers de lignes), Velocite (Kafka),
  Variete (SQL + Mongo + fichiers S3), Veracite (validation/nettoyage dans le lakehouse), Valeur (KPIs, alertes).
- Scale up / scale out : microservices + HPA Kubernetes (`k8s/cityflow.yaml`).
- SPOF / redondance / failover : services repliques (replicas 2), circuit breaker.
- Batch : `lakehouse/pipelines/weekly_excel.py`.
- Streaming : Kafka + Spark Structured Streaming (`streaming/`).
- Lambda : batch (Delta) + speed (Kafka/Spark) qui alimentent le serving (dashboard).
- Kafka, Spark, Data Lake, Data Warehouse (zone consumption), ETL/ELT (zones medallion).

## Cours 2 - Plateformes data distribuees
- Decouplage stockage / calcul : stockage objet S3 (MinIO) + moteurs Spark / delta-rs.
- Lakehouse : Delta Lake, ACID, time-travel, evolution de schema, 4 zones.
- Idempotence : `Idempotency-Key` + Redis (payments).
- Event sourcing : log d'evenements Kafka (topic vehicle.status).
- Stockage objet : service `storage` (binaires hors base, reference en base).
- IA en aval : RAG + base vectorielle pgvector (`services/ai/rag.py`, `003_ai_vector.sql`).
- (Conceptuel) CAP, consensus, replication, partitionnement : documentes dans le dossier.

## Cours 3 - Architecture microservices
- Responsabilite unique, autonomie (1 base/schema par service), deploiement independant (Dockerfiles).
- REST (tous les services) + GraphQL (fleet).
- gRPC : service interne `fraud` (contrat `.proto`), appele par trips pendant la Saga.
- Communication evenementielle : Kafka (producer/consumer).
- Service discovery + health checks : Kubernetes (Services + probes readiness/liveness).
- Saga orchestree + compensation idempotente (trips).
- 2PC vs coherence eventuelle : explique dans le dossier.

## Cours 4 - Design & ingenierie d'API
- Contract-first : OpenAPI `docs/openapi/cityflow.yaml` + Swagger UI (`index.html`).
- Idempotence (Idempotency-Key), codes de statut fideles (201/402/403/404/409/429).
- REST : ressources nommees, verbes, versioning `/v1`.
- HATEOAS : champ `_links` sur la ressource trip (actions selon l'etat).
- GraphQL : agregation multi-champs ; vigilance N+1 documentee.
- API Gateway (NGINX) : routage, auth JWT en facade, rate limiting (token bucket, 429 + Retry-After).
