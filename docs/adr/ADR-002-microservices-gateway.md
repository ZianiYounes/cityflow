# ADR-002 : microservices, gateway et resilience

## Statut
Accepte.

## Contexte
Plusieurs domaines (auth, trajets, paiements, flotte, stations, IA) a faire evoluer
en parallele, a deux, sur un mois.

## Decision
- Un service par domaine (Flask), chacun maitre de ses donnees.
- Gateway NGINX en point d'entree unique : routage + rate-limit. Le JWT est revalide
  dans chaque service (defense en profondeur).
- Coherence inter-services par Saga (trips orchestre reservation + paiement, rollback si refus).
- Resilience des appels sortants : timeout, retry, circuit breaker (voir resilience.py).
- Idempotence des paiements par cle (Idempotency-Key + Redis).

## Consequences
Plus de jointure entre services : un affichage qui croise deux domaines passe par un
appel d'API. En echange, isolation forte (roles SQL par schema) et deploiement independant.
