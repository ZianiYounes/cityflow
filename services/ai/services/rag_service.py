import os
import re
import json
import math
import hashlib
import unicodedata

# --------------------------- configuration ---------------------------
EMBED_BACKEND = os.getenv("EMBED_BACKEND", "hash").lower()      # "ollama" | "hash"
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_EMBED_MODEL = os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")
# Les modeles d'embeddings attendent des prefixes de tache differents : on les
# choisit automatiquement selon le modele (surchargeables par variables d'env).
def _default_prefixes():
    m = OLLAMA_EMBED_MODEL.lower()
    if "mxbai" in m:
        # mxbai : pas de prefixe document, prefixe de recherche sur la requete.
        return "", "Represent this sentence for searching relevant passages: "
    # nomic-embed-text (et defaut) : prefixes search_document / search_query.
    return "search_document: ", "search_query: "


_DEF_DOC_PREFIX, _DEF_QUERY_PREFIX = _default_prefixes()
OLLAMA_DOC_PREFIX = os.getenv("OLLAMA_DOC_PREFIX", _DEF_DOC_PREFIX)
OLLAMA_QUERY_PREFIX = os.getenv("OLLAMA_QUERY_PREFIX", _DEF_QUERY_PREFIX)
# Generation : un LLM local redige la reponse a partir des passages trouves.
OLLAMA_GEN_MODEL = os.getenv("OLLAMA_GEN_MODEL", "mistral")
# ANSWER_MODE : "extractive" (renvoie le meilleur passage) ou "generative" (LLM).
ANSWER_MODE = os.getenv("ANSWER_MODE", "extractive").lower()

HASH_DIM = 256  # dimension du backend "hash" uniquement

# ------------------------- chargement de la base -------------------------
_HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KB_PATH = os.getenv("AI_KB_PATH", os.path.join(_HERE, "data", "kb.jsonl"))


def _load_kb(path=KB_PATH):
    """Retourne une liste de docs {id, theme, titre, contenu, texte}.
    texte = titre + contenu (ce qui est reellement indexe)."""
    docs = []
    try:
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                d = json.loads(line)
                d["texte"] = f"{d.get('titre', '')}. {d.get('contenu', '')}".strip()
                docs.append(d)
    except FileNotFoundError:
        print(f"[rag] base introuvable: {path} (0 document charge)", flush=True)
    return docs


KB = _load_kb()


_STOP = {"le", "la", "les", "un", "une", "des", "de", "du", "et", "ou", "a", "au",
         "aux", "en", "est", "sont", "ce", "ta", "ton", "tes", "sur", "pour",
         "quel", "quels", "quelle", "quelles", "que", "qui", "il", "elle"}


def _norm(text: str) -> str:
    """Minuscule, sans accents, alphanumerique uniquement."""
    t = unicodedata.normalize("NFKD", (text or "").lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9 ]+", " ", t)


# ------------------------- embeddings : backend hash -------------------------
def _bucket(token: str) -> int:
    # hash STABLE (hashlib) -> reproductible entre processus (contrairement a hash()).
    return int(hashlib.md5(token.encode()).hexdigest(), 16) % HASH_DIM


def _embed_hash(text: str):
    """Embedding deterministe maison : mots + trigrammes de caracteres
    (robuste au pluriel/singulier), normalise L2. Aucune dependance."""
    v = [0.0] * HASH_DIM
    for word in _norm(text).split():
        if not word or word in _STOP:
            continue
        v[_bucket(word)] += 1.0
        padded = f"#{word}#"
        for i in range(len(padded) - 2):
            v[_bucket(padded[i:i + 3])] += 1.0
    n = math.sqrt(sum(x * x for x in v)) or 1.0
    return [x / n for x in v]


# ------------------------- embeddings : backend Ollama -------------------------
def _embed_ollama(text: str):
    """Embedding via Ollama local (POST /api/embeddings). Aucune cle API.
    Prerequis : Ollama lance et un modele d'embeddings installe
    (ex. `ollama pull nomic-embed-text`)."""
    import requests
    r = requests.post(
        f"{OLLAMA_URL}/api/embeddings",
        json={"model": OLLAMA_EMBED_MODEL, "prompt": text},
        timeout=60,
    )
    r.raise_for_status()
    v = r.json()["embedding"]
    n = math.sqrt(sum(x * x for x in v)) or 1.0
    return [x / n for x in v]


def _embed(text: str):
    if EMBED_BACKEND == "ollama":
        return _embed_ollama(text)
    return _embed_hash(text)


def embed_doc(text: str):
    """Embedding d'un DOCUMENT (a l'ingestion)."""
    if EMBED_BACKEND == "ollama":
        return _embed(OLLAMA_DOC_PREFIX + text)
    return _embed(text)


def embed_query(text: str):
    """Embedding d'une REQUETE (a la recherche)."""
    if EMBED_BACKEND == "ollama":
        return _embed(OLLAMA_QUERY_PREFIX + text)
    return _embed(text)


# compat : embed() generique (sans prefixe)
embed = _embed


def cosine(a, b):
    return sum(x * y for x, y in zip(a, b))


def _vec_literal(vec):
    """Format attendu par pgvector : '[0.1,0.2,...]'."""
    return "[" + ",".join(f"{x:.6f}" for x in vec) + "]"


# -------------------- seuils de pertinence (anti-hallucination) --------------------
if EMBED_BACKEND == "ollama":
    # embeddings semantiques : on se fie a la similarite, pas aux mots communs.
    _THRESHOLD = float(os.getenv("RELEVANCE_THRESHOLD", "0.5"))
    _USE_WORD_GUARD = False
else:
    _THRESHOLD = float(os.getenv("RELEVANCE_THRESHOLD", "0.22"))
    _USE_WORD_GUARD = True


# ----------------------------- repli en memoire -----------------------------
_MEM = None  # calcule au premier appel (evite d'embed 250 docs a l'import)


def _mem():
    global _MEM
    if _MEM is None:
        _MEM = [(d, embed_doc(d["texte"])) for d in KB]
    return _MEM


def _search_memory_scored(query, k):
    qe = embed_query(query)
    scored = sorted(((cosine(qe, e), d) for d, e in _mem()),
                    key=lambda t: t[0], reverse=True)
    return scored[:k]


def _search_memory(query, k):
    return [d["contenu"] for _, d in _search_memory_scored(query, k)]


# ----------------------------- pgvector -----------------------------
def _pg():
    import psycopg2
    dsn = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5433/cityflow")
    dsn = dsn.replace("postgresql+psycopg2://", "postgresql://")
    return psycopg2.connect(dsn)


def ingest_pgvector(force=False):
    """Charge la base de connaissances dans ai.documents.
    A lancer une fois apres avoir cree la table (voir db/pgvector_ai.sql),
    avec le MEME EMBED_BACKEND que pour les requetes.
    force=True vide la table et recharge tout."""
    conn = _pg()
    cur = conn.cursor()
    if force:
        cur.execute("TRUNCATE ai.documents")
    cur.execute("SELECT count(*) FROM ai.documents")
    if force or cur.fetchone()[0] == 0:
        for d in KB:
            vec = _vec_literal(embed_doc(d["texte"]))
            cur.execute(
                "INSERT INTO ai.documents (id, theme, titre, content, embedding) "
                "VALUES (%s, %s, %s, %s, %s) "
                "ON CONFLICT (id) DO UPDATE SET theme=EXCLUDED.theme, "
                "titre=EXCLUDED.titre, content=EXCLUDED.content, embedding=EXCLUDED.embedding",
                (d["id"], d.get("theme"), d.get("titre"), d["contenu"], vec),
            )
        conn.commit()
    cur.close()
    conn.close()
    print(f"[rag] ingestion pgvector terminee ({len(KB)} documents, "
          f"backend={EMBED_BACKEND})", flush=True)


def _search_pgvector_scored(query, k):
    """Retourne [(content, similarite_cosine)] du plus proche au moins proche."""
    conn = _pg()
    cur = conn.cursor()
    vec = _vec_literal(embed_query(query))
    # <=> = distance cosine (pgvector). similarite = 1 - distance.
    cur.execute(
        "SELECT content, 1 - (embedding <=> %s) AS sim "
        "FROM ai.documents ORDER BY embedding <=> %s LIMIT %s",
        (vec, vec, k),
    )
    rows = [(r[0], float(r[1])) for r in cur.fetchall()]
    cur.close()
    conn.close()
    return rows


def search(query, k=3):
    """Retourne les k passages les plus proches (pour afficher les sources)."""
    if os.getenv("USE_PGVECTOR", "0") == "1":
        try:
            return [c for c, _ in _search_pgvector_scored(query, k)]
        except Exception as exc:
            print(f"[rag] pgvector indisponible ({exc}), repli memoire", flush=True)
    return _search_memory(query, k)


_FALLBACK = ("Je n'ai pas d'information precise la-dessus. Reformule ta question "
             "(compte, deblocage, tarifs, paiement, trajet, batterie, stationnement, "
             "pannes, zones, abonnement) ou contacte le support.")


def _words(text):
    out = set()
    for w in _norm(text).split():
        if len(w) >= 3 and w not in _STOP:
            out.add(w[:-1] if w.endswith("s") else w)
    return out


def _accept(query, content, sim):
    if sim < _THRESHOLD:
        return False
    if _USE_WORD_GUARD and not (_words(query) & _words(content)):
        return False
    return True


def _answer_extractive(query: str) -> str:
    """Renvoie LE document le plus pertinent (jamais une concatenation). Repli
    honnete si rien n'est assez proche (anti-hallucination)."""
    if os.getenv("USE_PGVECTOR", "0") == "1":
        try:
            hits = _search_pgvector_scored(query, 1)
            if hits and _accept(query, hits[0][0], hits[0][1]):
                return hits[0][0]
            return _FALLBACK
        except Exception:
            pass
    scored = _search_memory_scored(query, 1)
    if scored and _accept(query, scored[0][1]["contenu"], scored[0][0]):
        return scored[0][1]["contenu"]
    return _FALLBACK


def _generate_ollama(prompt: str) -> str:
    import requests
    r = requests.post(
        f"{OLLAMA_URL}/api/generate",
        json={"model": OLLAMA_GEN_MODEL, "prompt": prompt, "stream": False,
              "options": {"temperature": 0.1}},
        timeout=120,
    )
    r.raise_for_status()
    return r.json().get("response", "").strip()


def answer_generative(query: str, k: int = 4) -> str:
    """Recupere les k meilleurs passages puis demande au LLM local de rediger
    LA reponse, uniquement a partir de ces passages (sinon : ne sait pas)."""
    passages = search(query, k)
    if not passages:
        return _FALLBACK
    contexte = "\n".join(f"- {p}" for p in passages)
    prompt = (
        "Tu es l'assistant du service de mobilite partagee CityFlow. "
        "Reponds en francais, de maniere breve et claire, en t'appuyant "
        "UNIQUEMENT sur le contexte ci-dessous. Si la reponse n'y figure pas, "
        "dis simplement que tu n'as pas l'information et invite a contacter le support. "
        "N'invente rien.\n\n"
        f"Contexte:\n{contexte}\n\n"
        f"Question: {query}\nReponse:"
    )
    try:
        out = _generate_ollama(prompt)
        return out or passages[0]
    except Exception as exc:
        print(f"[rag] generation indisponible ({exc}), repli extractif", flush=True)
        return passages[0]


def answer(query: str) -> str:
    """Point d'entree. ANSWER_MODE=generative -> le LLM redige la reponse ;
    sinon -> renvoie le meilleur passage (extractif)."""
    if ANSWER_MODE == "generative":
        return answer_generative(query)
    return _answer_extractive(query)


# Ingestion en ligne de commande (depuis le dossier du service ai) :
#   EMBED_BACKEND=ollama USE_PGVECTOR=1 python -m services.rag_service
if __name__ == "__main__":
    ingest_pgvector(force=True)
