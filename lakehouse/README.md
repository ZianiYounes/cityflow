# Lakehouse (MinIO + Delta Lake)

Data lake de CityFlow, architecture medallion a 4 zones sur MinIO (compatible S3) :
`raw` -> `staging` -> `curated` -> `consumption`. Format Delta (ACID + time-travel).

## Lancer

1. Demarrer MinIO (`docker compose up minio`), creer le bucket `cityflow`.
2. Pipeline d'ingestion (Dev B) :
   ```
   pip install -r lakehouse/requirements.txt
   spark-submit --packages io.delta:delta-spark_2.12:3.2.0,org.apache.hadoop:hadoop-aws:3.3.4 \
     lakehouse/pipelines/ingest.py
   ```
   Ecrit les 4 zones et demontre le time-travel (`DESCRIBE HISTORY` + `versionAsOf`).
3. Batch du samedi (Dev A) : Excel des nouveautes de la semaine
   ```
   python lakehouse/pipelines/weekly_excel.py
   ```
   Sortie : `lakehouse/exports/cityflow_<annee>-S<semaine>.xlsx`.

## Securite
Une policy MinIO par zone : le pipeline ecrit raw/staging/curated, la BI lit
seulement `consumption`. Les tables Delta gardent l'historique pour l'audit.
