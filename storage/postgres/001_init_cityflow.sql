-- ============================================================
-- CityFlow -- initialisation PostgreSQL
-- Une base "cityflow", un schema + un role par service.
-- A lancer dans le Query Tool de pgAdmin, CONNECTE a la base "cityflow".
-- (CREATE DATABASE se lance a part : voir le message.)
-- Prix en CENTIMES (int). Les liens inter-services (user_id, vehicle_id,
-- trip_id, station_id) sont APPLICATIFS : pas de FK entre schemas.
-- ============================================================

-- ------------------------------------------------------------
-- 1. Roles applicatifs (1 par service). Remplace 'change_me' par un .env.
-- ------------------------------------------------------------
DO $$
BEGIN
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname='svc_auth')     THEN CREATE ROLE svc_auth     LOGIN PASSWORD 'change_me'; END IF;
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname='svc_trips')    THEN CREATE ROLE svc_trips    LOGIN PASSWORD 'change_me'; END IF;
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname='svc_stations') THEN CREATE ROLE svc_stations LOGIN PASSWORD 'change_me'; END IF;
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname='svc_payments') THEN CREATE ROLE svc_payments LOGIN PASSWORD 'change_me'; END IF;
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname='svc_ai')       THEN CREATE ROLE svc_ai       LOGIN PASSWORD 'change_me'; END IF;
END $$;

-- ------------------------------------------------------------
-- 2. Un schema par service
-- ------------------------------------------------------------
CREATE SCHEMA IF NOT EXISTS auth     AUTHORIZATION svc_auth;
CREATE SCHEMA IF NOT EXISTS trips    AUTHORIZATION svc_trips;
CREATE SCHEMA IF NOT EXISTS stations AUTHORIZATION svc_stations;
CREATE SCHEMA IF NOT EXISTS payments AUTHORIZATION svc_payments;
CREATE SCHEMA IF NOT EXISTS ai       AUTHORIZATION svc_ai;
REVOKE ALL ON SCHEMA public FROM PUBLIC;

-- ------------------------------------------------------------
-- 3. Schema AUTH
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS auth.users (
  id            SERIAL PRIMARY KEY,
  email         TEXT NOT NULL UNIQUE,
  password_hash TEXT NOT NULL,                 -- bcrypt / argon2, jamais en clair
  is_active     BOOLEAN NOT NULL DEFAULT true,
  created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS auth.roles (
  id          SERIAL PRIMARY KEY,
  name        TEXT NOT NULL UNIQUE,
  description TEXT
);
CREATE TABLE IF NOT EXISTS auth.user_roles (
  user_id INTEGER NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
  role_id INTEGER NOT NULL REFERENCES auth.roles(id) ON DELETE CASCADE,
  PRIMARY KEY (user_id, role_id)
);
INSERT INTO auth.roles (name, description) VALUES
  ('admin',           'Responsable plateforme : tout lire/ecrire, gere les utilisateurs'),
  ('fleet_manager',   'Equipe flotte : gere les vehicules et les stations'),
  ('analyst',         'BI / marketing : lecture seule'),
  ('ops',             'Equipe terrain : reequilibrage, recharge, pannes'),
  ('service_account', 'Compte technique inter-services')
ON CONFLICT (name) DO NOTHING;

-- ------------------------------------------------------------
-- 4. Schema STATIONS
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS stations.stations (
  id       SERIAL PRIMARY KEY,
  name     TEXT NOT NULL,
  lat      DOUBLE PRECISION NOT NULL,
  lng      DOUBLE PRECISION NOT NULL,
  capacity INTEGER NOT NULL CHECK (capacity >= 0)
);
CREATE TABLE IF NOT EXISTS stations.zones (
  id   SERIAL PRIMARY KEY,
  name TEXT NOT NULL,
  area JSONB                                   -- polygone GeoJSON de la zone
);
INSERT INTO stations.stations (name, lat, lng, capacity) VALUES
  ('Bastille',     48.8532, 2.3692, 30),
  ('Chatelet',     48.8580, 2.3470, 25),
  ('Republique',   48.8674, 2.3636, 35),
  ('Nation',       48.8483, 2.3958, 20),
  ('Gare de Lyon', 48.8449, 2.3735, 40)
ON CONFLICT DO NOTHING;

-- ------------------------------------------------------------
-- 5. Schema TRIPS
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS trips.trips (
  id               SERIAL PRIMARY KEY,
  user_id          INTEGER NOT NULL,           -- lien vers auth.users
  vehicle_id       INTEGER NOT NULL,           -- lien vers la flotte Mongo
  start_station_id INTEGER NOT NULL,           -- lien vers stations.stations
  end_station_id   INTEGER,
  started_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
  ended_at         TIMESTAMPTZ,
  distance_m       INTEGER CHECK (distance_m >= 0),
  price_cents      INTEGER CHECK (price_cents >= 0),
  status           TEXT NOT NULL DEFAULT 'reserved'
                   CHECK (status IN ('reserved','ongoing','finished','cancelled'))
);
CREATE INDEX IF NOT EXISTS idx_trips_user    ON trips.trips(user_id);
CREATE INDEX IF NOT EXISTS idx_trips_vehicle ON trips.trips(vehicle_id);
CREATE INDEX IF NOT EXISTS idx_trips_status  ON trips.trips(status);
CREATE INDEX IF NOT EXISTS idx_trips_started ON trips.trips(started_at);

-- ------------------------------------------------------------
-- 6. Schema PAYMENTS
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS payments.payments (
  id           SERIAL PRIMARY KEY,
  trip_id      INTEGER NOT NULL,               -- lien vers trips.trips (pas de FK inter-service)
  amount_cents INTEGER NOT NULL CHECK (amount_cents >= 0),
  status       TEXT NOT NULL DEFAULT 'pending'
               CHECK (status IN ('pending','authorized','captured','refused','refunded')),
  created_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_payments_trip ON payments.payments(trip_id);

-- ------------------------------------------------------------
-- 7. Droits : chaque role ne voit QUE son schema
-- ------------------------------------------------------------
GRANT USAGE ON SCHEMA auth     TO svc_auth;
GRANT USAGE ON SCHEMA trips    TO svc_trips;
GRANT USAGE ON SCHEMA stations TO svc_stations;
GRANT USAGE ON SCHEMA payments TO svc_payments;
GRANT USAGE ON SCHEMA ai       TO svc_ai;

GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA auth     TO svc_auth;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA trips    TO svc_trips;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA stations TO svc_stations;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA payments TO svc_payments;

GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA auth     TO svc_auth;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA trips    TO svc_trips;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA stations TO svc_stations;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA payments TO svc_payments;

-- ------------------------------------------------------------
-- 8. (Optionnel) IA / embeddings -- necessite l'extension pgvector
--    (image Docker pgvector/pgvector:pg17). Si pgvector n'est pas installe,
--    SEULE cette section echoue ; tout le reste est deja cree.
-- ------------------------------------------------------------
CREATE EXTENSION IF NOT EXISTS vector;
CREATE TABLE IF NOT EXISTS ai.embeddings (
  id         SERIAL PRIMARY KEY,
  source     TEXT NOT NULL,                    -- ex: 'faq', 'vehicle', 'zone'
  ref_id     INTEGER,
  content    TEXT NOT NULL,
  embedding  vector(384),                      -- all-MiniLM-L6-v2 = 384 dimensions
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES    IN SCHEMA ai TO svc_ai;
GRANT USAGE, SELECT          ON ALL SEQUENCES IN SCHEMA ai TO svc_ai;

-- Verification rapide (optionnel) :
-- SELECT schema_name FROM information_schema.schemata WHERE schema_name IN ('auth','trips','stations','payments','ai');
-- SELECT name FROM auth.roles;
-- SELECT name, lat, lng FROM stations.stations;
