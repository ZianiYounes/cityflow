from pathlib import Path
from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parents[2] / ".env")
import os
import io
import uuid
from flask import Flask, request, jsonify, g, Response
from sqlalchemy import select
from minio import Minio
from prometheus_client import make_wsgi_app
from werkzeug.middleware.dispatcher import DispatcherMiddleware
from db import SessionLocal
from models import MediaFile
from security import require_role

MINIO_ENDPOINT = os.getenv("MINIO_ENDPOINT", "localhost:9000")
ACCESS = os.getenv("MINIO_ROOT_USER", "minioadmin")
SECRET = os.getenv("MINIO_ROOT_PASSWORD", "minioadmin")
BUCKET = os.getenv("MEDIA_BUCKET", "cityflow-media")

client = Minio(MINIO_ENDPOINT, access_key=ACCESS, secret_key=SECRET, secure=False)


def ensure_bucket():
    try:
        if not client.bucket_exists(BUCKET):
            client.make_bucket(BUCKET)
            print(f"[storage] bucket '{BUCKET}' cree", flush=True)
    except Exception as exc:
        print(f"[storage] MinIO injoignable ({exc}) -- demarre MinIO sur :9000", flush=True)


ensure_bucket()

app = Flask(__name__)
app.wsgi_app = DispatcherMiddleware(app.wsgi_app, {"/metrics": make_wsgi_app()})
from flask_cors import CORS  
CORS(app)


def _meta(r):
    return {
        "id": r.id, "owner_id": r.owner_id, "kind": r.kind, "bucket": r.bucket,
        "object_key": r.object_key, "content_type": r.content_type,
        "size_bytes": r.size_bytes,
    }


@app.get("/health")
def health():
    return jsonify(service="storage", status="ok", bucket=BUCKET)


@app.post("/v1/files")
@require_role() 
def upload():
    if "file" not in request.files:
        return jsonify(error="champ 'file' requis (multipart)"), 400
    f = request.files["file"]
    kind = request.form.get("kind", "generic")
    data = f.read()
    key = f"{kind}/{uuid.uuid4().hex}_{f.filename}"
    client.put_object(
        BUCKET, key, io.BytesIO(data), length=len(data),
        content_type=f.content_type or "application/octet-stream",
    )
    
    with SessionLocal() as s:
        row = MediaFile(
            owner_id=int(g.user_id), kind=kind, bucket=BUCKET, object_key=key,
            content_type=f.content_type, size_bytes=len(data),
        )
        s.add(row)
        s.commit()
        meta = _meta(row)
    return jsonify(meta), 201


@app.get("/v1/files")
@require_role()
def list_files():
    with SessionLocal() as s:
        rows = s.execute(select(MediaFile).order_by(MediaFile.id.desc())).scalars().all()
        return jsonify([_meta(r) for r in rows])


@app.get("/v1/files/<int:file_id>")
@require_role()
def get_file(file_id):
    with SessionLocal() as s:
        r = s.get(MediaFile, file_id)
        if not r:
            return jsonify(error="not found"), 404
        meta = _meta(r)
        meta["download_url"] = f"/v1/files/{r.id}/download"
        return jsonify(meta)


@app.get("/v1/files/<int:file_id>/download")
@require_role()
def download(file_id):
    with SessionLocal() as s:
        r = s.get(MediaFile, file_id)
        if not r:
            return jsonify(error="not found"), 404
        bucket, key, ctype = r.bucket, r.object_key, r.content_type
    obj = client.get_object(bucket, key)
    data = obj.read()
    obj.close()
    obj.release_conn()
    return Response(data, content_type=ctype or "application/octet-stream")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "8007")))
