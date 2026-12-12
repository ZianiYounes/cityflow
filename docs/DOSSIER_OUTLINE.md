# Dossier technique -- plan (15 a 25 pages)

1. Contexte et cas d'usage (CityFlow, mobilite partagee temps reel a Paris).
2. Architecture cible (schema en couches, 6 microservices, gateway, flux).
3. Volet 1 -- Stockage : modele PostgreSQL (schemas par service) + MongoDB (flotte),
   index, partitionnement, sauvegarde/restauration. ADR-001.
4. Volet 2 -- Data Lake : zones raw/staging/curated/consumption (MinIO + Delta),
   qualite, time-travel, batch Excel du samedi.
5. Volet 3 -- Plateforme & API : microservices, REST + GraphQL contract-first, gateway,
   resilience (timeout/retry/circuit breaker), Saga, idempotence, observabilite. ADR-002.
6. Volet 4 -- Temps reel : Kafka + Spark, fenetres, watermark, checkpoint, exactly-once,
   cas d'usage (panne, batterie, zone en tension).
7. Securite : JWT, RBAC (5 roles, matrice des droits), secrets hors depot.
8. Difficultes et arbitrages.
9. Repartition du binome et organisation (GitHub, CI).
10. Annexes : schemas de donnees, OpenAPI/GraphQL, guide d'installation.
