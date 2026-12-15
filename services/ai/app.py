from pathlib import Path
from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parents[2] / ".env")

import os
import re
import unicodedata
from flask import Flask, request, jsonify
from prometheus_client import make_wsgi_app
from werkzeug.middleware.dispatcher import DispatcherMiddleware

from security import require_role
import rag  # RAG + base vectorielle (cours 2)

app = Flask(__name__)

from flask_cors import CORS
CORS(app)
app.wsgi_app = DispatcherMiddleware(app.wsgi_app, {"/metrics": make_wsgi_app()})


def _norm(t: str) -> str:
    t = unicodedata.normalize("NFKD", (t or "").lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9 ]+", " ", t)


# Mots qui signalent une question de CONNAISSANCE -> on va au RAG.
_KNOWLEDGE = ("comment", "pourquoi", "tarif", "prix", "combien", "cout", "coute",
              "fonctionne", "securise", "paiement", "batterie", "panne", "nfc",
              "qr", "role", "kafka", "spark", "stockage", "fichier")
# Mots qui signalent une demande de DISPONIBILITE -> on renvoie vers la carte.
_AVAILABILITY = ("proche", "dispo", "disponible", "ou est", "ou sont", "je veux",
                 "trouve", "louer", "reserver", "velo", "trottinette", "trotinette",
                 "voiture", "scooter")


def rule_answer(message: str):
    """Reponses deterministes. None -> on laisse le RAG repondre."""
    m = _norm(message)
    if any(w in m for w in ("bonjour", "salut", "hello", "coucou", "bonsoir")):
        return ("Bonjour, je suis l'assistant CityFlow. Pose-moi une question sur le "
                "deblocage, les tarifs, le paiement, les pannes ou la batterie.")
    # une question de connaissance prime sur le mot 'velo' -> RAG
    if any(w in m for w in _KNOWLEDGE):
        return None
    if any(w in m for w in _AVAILABILITY):
        return ("Pour voir les vehicules disponibles pres de toi, ouvre l'onglet "
                "Explorer : la carte affiche les velos et trottinettes autour de ta position.")
    if any(w in m for w in ("mon trajet", "suivi", "suivre", "en cours", "ma course")):
        return "Ton trajet en cours est visible dans l'onglet Trajets, avec le minuteur et le cout."
    return None


@app.get("/health")
def health():
    return jsonify(service="ai", status="ok")


@app.post("/v1/ai/chat")
@require_role()
def chat():
    data = request.get_json(silent=True) or {}
    msg = data.get("message", "")
    reply = rule_answer(msg)
    source = "regles"
    if reply is None:
        reply = rag.answer(msg)          # base de connaissances (RAG)
        source = "rag"
    return jsonify(reply=reply, source=source)


@app.post("/v1/ai/rag")
@require_role()
def rag_search():
    """Recherche augmentee (RAG) : reponse + passages sources."""
    data = request.get_json(silent=True) or {}
    q = data.get("message", "")
    return jsonify(reply=rag.answer(q), sources=rag.search(q, k=3))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "8006")))