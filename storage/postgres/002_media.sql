-- CityFlow : schema media. Les binaires sont dans MinIO, la base ne garde que la reference.
\c cityflow

CREATE SCHEMA IF NOT EXISTS media;

CREATE TABLE IF NOT EXISTS media.files (
  id            SERIAL PRIMARY KEY,
  owner_id      INTEGER,
  kind          TEXT,
  bucket        TEXT NOT NULL,       -- bucket MinIO
  object_key    TEXT NOT NULL,       -- cle de l'objet dans MinIO
  content_type  TEXT,
  size_bytes    INTEGER,
  created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
  -- NB : aucune colonne bytea / blob : le binaire ne vit PAS en base.
);
