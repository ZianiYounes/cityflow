# Streaming temps reel (Kafka + Spark)

Volet temps reel de CityFlow. Contrat d'evenement partage (topic `vehicle.status`) :
`{ vehicle_id, type, lat, lng, zone, battery_pct, status, ts }`, `status` dans `ok | panne | recharge`.

## Lancer

1. Demarrer Kafka (via `docker compose up kafka`).
2. Producer (Dev B) : simule les pings GPS des vehicules
   ```
   pip install -r streaming/requirements.txt
   python streaming/producers/gps_producer.py
   ```
3. Job Spark (Dev A) : detecte panne / batterie faible / zone en tension, publie dans `vehicle.alerts`
   ```
   spark-submit --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.2 \
     streaming/jobs/alerts_job.py
   ```

Les alertes s'affichent en console et partent dans le topic `vehicle.alerts`,
que l'equipe ops et le dashboard consomment.
