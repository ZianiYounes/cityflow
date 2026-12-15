import os
import math
DIM = 64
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


def embed(text: str):
    v = [0.0] * DIM
    for tok in (text or "").lower().split():
        tok = "".join(c for c in tok if c.isalnum())
        if not tok:
            continue
        v[hash(tok) % DIM] += 1.0
    n = math.sqrt(sum(x * x for x in v)) or 1.0
    return [x / n for x in v]


def cosine(a, b):
    return sum(x * y for x, y in zip(a, b))

_MEM = [(doc, embed(doc)) for doc in CORPUS]


def _search_memory(query, k):
    qe = embed(query)
    scored = sorted(_MEM, key=lambda d: cosine(qe, d[1]), reverse=True)
    return [doc for doc, _ in scored[:k]]


def _pg():
    import psycopg2
    dsn = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5433/cityflow")
    dsn = dsn.replace("postgresql+psycopg2://", "postgresql://")
    return psycopg2.connect(dsn)


def ingest_pgvector():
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


def answer(query: str) -> str:
    hits = search(query, k=2)
    if not hits:
        return "Je n'ai pas d'information precise la-dessus pour le moment."
    return hits[0] if len(hits) == 1 else f"{hits[0]} {hits[1]}"
