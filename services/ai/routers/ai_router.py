"""Couche routers : endpoints du chatbot (regles + RAG)."""
from flask import Blueprint, request, jsonify
from security import require_role
from services import assistant_service
from services import rag_service as rag

bp = Blueprint("ai", __name__)


@bp.post("/v1/ai/chat")
@require_role()
def chat():
    msg = (request.get_json(silent=True) or {}).get("message", "")
    reply = assistant_service.rule_answer(msg)
    source = "regles"
    if reply is None:
        reply = rag.answer(msg)
        source = "rag"
    return jsonify(reply=reply, source=source)


@bp.post("/v1/ai/rag")
@require_role()
def rag_search():
    q = (request.get_json(silent=True) or {}).get("message", "")
    return jsonify(reply=rag.answer(q), sources=rag.search(q, k=3))
