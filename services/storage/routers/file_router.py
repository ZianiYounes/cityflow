"""Couche routers : endpoints REST des fichiers."""
from flask import Blueprint, request, jsonify, g, Response
from security import require_role
from services import file_service

bp = Blueprint("storage", __name__)


@bp.post("/v1/files")
@require_role()
def upload():
    if "file" not in request.files:
        return jsonify(error="champ 'file' requis (multipart)"), 400
    f = request.files["file"]
    out = file_service.upload(int(g.user_id), request.form.get("kind", "generic"),
                              f.filename, f.content_type, f.read())
    return jsonify(out), 201


@bp.get("/v1/files")
@require_role()
def list_files():
    return jsonify(file_service.list_files())


@bp.get("/v1/files/<int:file_id>")
@require_role()
def get_file(file_id):
    out = file_service.get_meta(file_id)
    if out is None:
        return jsonify(error="not found"), 404
    return jsonify(out)


@bp.get("/v1/files/<int:file_id>/download")
@require_role()
def download(file_id):
    res = file_service.download(file_id)
    if res is None:
        return jsonify(error="not found"), 404
    data, ctype = res
    return Response(data, content_type=ctype or "application/octet-stream")
