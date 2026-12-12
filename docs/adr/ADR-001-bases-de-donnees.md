# ADR-001 : choix des bases de donnees

## Statut
Accepte.

## Contexte
Plateforme de mobilite partagee temps reel : trajets et paiements (coherence forte),
flotte a attributs variables (velo, trottinette, voiture), etat live a tres faible latence.

## Options
- Tout en PostgreSQL : simple, mais rigide pour la flotte heterogene.
- Tout en MongoDB : souple, mais transactions multi-documents plus lourdes pour les trajets.
- Mixte PostgreSQL + MongoDB + Redis.

## Decision
- PostgreSQL pour trips, stations, payments, auth : ACID, on ne double-reserve pas un vehicule.
- MongoDB pour la flotte : documents a attributs variables selon le type.
- Redis pour l'etat live, l'idempotence de la Saga et le rate-limit.
- MinIO + Delta pour l'analytique (lake), hors chemin transactionnel.

## Consequences
Pas de cle etrangere entre services : les liens (user_id, vehicle_id, trip_id) sont
verifies par le code via les API. Un schema et un role PostgreSQL par service.
