
from pathlib import Path
from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parents[2] / ".env")

import os
from flask import Flask, request, jsonify
from prometheus_client import make_wsgi_app
from werkzeug.middleware.dispatcher import DispatcherMiddleware

from security import require_role
import rag  # RAG + base vectorielle (cours 2)

app = Flask(__name__)

from flask_cors import CORS
CORS(app)
app.wsgi_app = DispatcherMiddleware(app.wsgi_app, {"/metrics": make_wsgi_app()})

# Etat live simule (sera branche sur Redis / le flux temps reel du binome).
NEAREST = {"station": "Bastille", "distance_m": 120, "type": "velo"}


def answer(message: str) -> str:
    m = (message or "").lower()
    if any(w in m for w in ["proche", "dispo", "trouve", "velo", "trottinette", "voiture"]):
        return (f"Le vehicule disponible le plus proche est un {NEAREST['type']} "
                f"a la station {NEAREST['station']}, environ {NEAREST['distance_m']} m.")
    if any(w in m for w in ["trajet", "course", "suivi", "commande"]):
        return "Ton dernier trajet est en cours. Tu peux le suivre dans l'onglet Trajets."
    if "panne" in m:
        return "Un vehicule en panne est bloque automatiquement et l'equipe ops recoit l'alerte en temps reel."
    if "batterie" in m:
        return "Les vehicules sous 15 % de batterie sont retires et mis en recharge par l'equipe terrain."
    if any(w in m for w in ["bonjour", "salut", "hello", "coucou"]):
        return "Bonjour, je suis l'assistant CityFlow. Vehicule proche, suivi de trajet, pannes, batterie : demande-moi."
    return "Je peux t'aider sur les vehicules disponibles, le suivi de trajet, les pannes et la batterie."


@app.get("/health")
def health():
    return jsonify(service="ai", status="ok")


@app.post("/v1/ai/chat")
@require_role()
def chat():
    data = request.get_json(silent=True) or {}
    msg = data.get("message", "")
    reply = answer(msg)
    # si l'assistant a regles ne sait pas, on complete par le RAG (base vectorielle)
    if reply.startswith("Je peux t'aider"):
        reply = rag.answer(msg)
    return jsonify(reply=reply)


@app.post("/v1/ai/rag")
@require_role()
def rag_search():
    """Recherche augmentee (RAG) : renvoie les passages pertinents + une reponse."""
    data = request.get_json(silent=True) or {}
    q = data.get("message", "")
    return jsonify(reply=rag.answer(q), sources=rag.search(q, k=3))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "8006")))
