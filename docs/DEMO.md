# Script de demonstration (20 a 30 min)

Pre-requis : infra + auth, trips, payments, ai, gateway lances ; front sur localhost:5173.

1. Connexion (page login) en admin. Montrer le JWT recupere, l'arrivee sur le dashboard.
2. RBAC : se reconnecter en analyst (cree dans la page Admin), montrer que les onglets
   changent, puis une action reservee admin qui renvoie 403.
3. Carte de Paris (Leaflet) : vehicules colores par statut.
4. Nouveau trajet (carte bancaire animee) : montant normal -> trajet ongoing (Saga ok).
5. Nouveau trajet, montant eleve -> paiement refuse 402, trajet annule (compensation Saga),
   la carte passe au rouge.
6. Resilience : couper le service payments, relancer un trajet -> circuit breaker / retry,
   le trajet est proprement annule, pas de blocage.
7. Chatbot : poser une question ("un velo pres de Bastille ?") -> reponse du service IA.
8. Observabilite : page Sante (services OK/KO), Grafana (latence, erreurs, /metrics).
9. (avec le binome) Temps reel : une panne poussee dans Kafka -> alerte immediate sur le dashboard.

A garder sous la main : captures du 403, de la Saga qui annule, de l'alerte temps reel.
