# ADR-000 : stack technique

## Statut
Accepte.

## Contexte
Plateforme de mobilite partagee temps reel, en binome, sur un mois. 4 volets a couvrir.

## Decision
Python/Flask pour les microservices, React pour le dashboard, NGINX en gateway,
PostgreSQL + MongoDB pour le stockage, Redis pour l'etat live, Kafka + Spark pour
le temps reel, MinIO + Delta pour le lake, Docker pour tout lancer en une commande.

## Consequences
Un depot mono-repo, un service = une petite app Flask, isolation des donnees par schema.
