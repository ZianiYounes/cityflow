-- CityFlow : base vectorielle pour le RAG de l'assistant IA (cours 2 : IA en aval).
-- Necessite l'extension pgvector. Le binaire est dans MinIO/S3 ? non : ici ce sont
-- des embeddings (vecteurs) stockes dans PostgreSQL via pgvector.
\c cityflow

CREATE EXTENSION IF NOT EXISTS vector;

CREATE SCHEMA IF NOT EXISTS ai;

CREATE TABLE IF NOT EXISTS ai.documents (
  id         SERIAL PRIMARY KEY,
  content    TEXT NOT NULL,
  embedding  vector(64)          -- dimension de l'embedding (voir rag.py)
);

-- index de recherche par similarite cosine
CREATE INDEX IF NOT EXISTS documents_embedding_idx
  ON ai.documents USING ivfflat (embedding vector_cosine_ops) WITH (lists = 10);
