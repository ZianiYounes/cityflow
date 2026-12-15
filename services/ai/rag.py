"""RAG (Retrieval-Augmented Generation) pour l'assistant CityFlow -- cours 2.

Transforme les documents (FAQ, fiches) en vecteurs (embeddings) et retrouve les
plus pertinents par similarite cosine. Deux modes :
  - pgvector (base vectorielle dans PostgreSQL) si USE_PGVECTOR=1 et dispo
  - repli en memoire (pur Python) sinon, pour que la demo tourne partout.

L'embedding ici est volontairement simple (hachage de mots + trigrammes) : il ne
depend d'aucune cle LLM et suffit a demontrer le principe. En production on
brancherait un vrai modele d'embeddings (sentence-transformers, OpenAI, etc.).
"""
import os
import re
import math
import hashlib
import unicodedata

DIM = 256

# Base de connaissances de l'assistant (data product "catalogue/faq").
CORPUS = [
    "Pour debloquer un vehicule, approche ton telephone du badge NFC ou scanne le QR code dans l'application.",
    "Le tarif est de 1 euro de deblocage puis 0,20 euro par minute d'utilisation.",
    "Un vehicule dont la batterie passe sous 15 pour cent est retire et mis en recharge par l'equipe terrain.",
    "Un vehicule en panne est bloque automatiquement et l'equipe ops recoit une alerte en temps reel.",
    "Les bornes (stations) indiquent leur capacite et les vehicules disponibles a proximite.",
    "Il existe quatre roles : admin, gestion de flotte, analyste et terrain (ops), chacun avec son tableau de bord.",
    "Le paiement est securise et idempotent : si le reseau coupe, ta transaction n'est jamais debitee deux fois.",
    "Tu peux suivre ton trajet en cours sur la carte, du point de depart jusqu'a ta position actuelle.",
    "Les donnees temps reel des vehicules passent par Kafka puis sont traitees par Spark pour detecter pannes et zones en tension.",
    "Les fichiers (justificatifs, exports) sont stockes dans un stockage objet S3, jamais directement en base.",
]


_STOP = {"le", "la", "les", "un", "une", "des", "de", "du", "et", "ou", "a", "au",
         "aux", "en", "est", "sont", "ce", "ta", "ton", "tes", "sur", "pour",
         "quel", "quels", "quelle", "quelles", "que", "qui", "il", "elle"}


def _norm(text: str) -> str:
    """Minuscule, sans accents, alphanumerique uniquement."""
    t = unicodedata.normalize("NFKD", (text or "").lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9 ]+", " ", t)


def _bucket(token: str) -> int:
    # hash STABLE (hashlib) -> reproductible entre processus (contrairement a hash()).
    return int(hashlib.md5(token.encode()).hexdigest(), 16) % DIM


def embed(text: str):
    """Embedding deterministe : mots + trigrammes de caracteres (robuste au
    pluriel/singulier, ex. 'tarif' ~ 'tarifs'), normalise L2."""
    v = [0.0] * DIM
    for word in _norm(text).split():
        if not word or word in _STOP:
            continue
        v[_bucket(word)] += 1.0                 # mot entier
        padded = f"#{word}#"
        for i in range(len(padded) - 2):        # trigrammes de caracteres
            v[_bucket(padded[i:i + 3])] += 1.0
    n = math.sqrt(sum(x * x for x in v)) or 1.0
    return [x / n for x in v]


def cosine(a, b):
    return sum(x * y for x, y in zip(a, b))


# ----------------------------- repli en memoire -----------------------------
_MEM = [(doc, embed(doc)) for doc in CORPUS]


def _search_memory(query, k):
    qe = embed(query)
    scored = sorted(_MEM, key=lambda d: cosine(qe, d[1]), reverse=True)
    return [doc for doc, _ in scored[:k]]


# ----------------------------- pgvector -----------------------------
def _pg():
    import psycopg2
    dsn = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5433/cityflow")
    dsn = dsn.replace("postgresql+psycopg2://", "postgresql://")
    return psycopg2.connect(dsn)


def ingest_pgvector():
    """Charge le CORPUS dans ai.documents (a lancer une fois)."""
    conn = _pg()
    cur = conn.cursor()
    cur.execute("SELECT count(*) FROM ai.documents")
    if cur.fetchone()[0] == 0:
        for doc in CORPUS:
            vec = "[" + ",".join(f"{x:.6f}" for x in embed(doc)) + "]"
            cur.execute("INSERT INTO ai.documents (content, embedding) VALUES (%s, %s)", (doc, vec))
        conn.commit()
    conn.close()


def _search_pgvector(query, k):
    conn = _pg()
    cur = conn.cursor()
    vec = "[" + ",".join(f"{x:.6f}" for x in embed(query)) + "]"
    cur.execute("SELECT content FROM ai.documents ORDER BY embedding <=> %s LIMIT %s", (vec, k))
    rows = [r[0] for r in cur.fetchall()]
    conn.close()
    return rows


def search(query, k=3):
    if os.getenv("USE_PGVECTOR", "0") == "1":
        try:
            return _search_pgvector(query, k)
        except Exception as exc:
            print(f"[rag] pgvector indisponible ({exc}), repli memoire", flush=True)
    return _search_memory(query, k)


_FALLBACK = ("Je n'ai pas d'information precise la-dessus. Reformule ta question "
             "(deblocage, tarifs, paiement, batterie, pannes, stations) ou contacte le support.")
_THRESHOLD = 0.22  # en dessous : on prefere dire qu'on ne sait pas (anti-hallucination)


def _best_memory(query):
    qe = embed(query)
    scored = sorted(((cosine(qe, e), doc) for doc, e in _MEM), reverse=True)
    return scored[0] if scored else (0.0, None)


def _words(text):
    """Mots de contenu, racine simplifiee (pluriel) pour comparer question/doc."""
    out = set()
    for w in _norm(text).split():
        if len(w) >= 3 and w not in _STOP:
            out.add(w[:-1] if w.endswith("s") else w)
    return out


def answer(query: str) -> str:
    """Renvoie LE document le plus pertinent (jamais une concatenation). Repli
    honnete si rien n'est assez proche OU si aucun mot de la question ne figure
    dans le document retenu (anti-hallucination)."""
    if os.getenv("USE_PGVECTOR", "0") == "1":
        try:
            hits = _search_pgvector(query, 1)
            return hits[0] if hits else _FALLBACK
        except Exception:
            pass
    score, doc = _best_memory(query)
    if doc is None or score < _THRESHOLD:
        return _FALLBACK
    if not (_words(query) & _words(doc)):   # aucun mot commun -> hors-sujet
        return _FALLBACK
    return doc