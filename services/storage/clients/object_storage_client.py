"""Couche clients : stockage objet MinIO/S3. Le binaire va ICI, pas en base."""
import io
from minio import Minio
from config import settings

_client = Minio(settings.MINIO_ENDPOINT, access_key=settings.MINIO_ACCESS,
                secret_key=settings.MINIO_SECRET, secure=False)


def ensure_bucket():
    try:
        if not _client.bucket_exists(settings.BUCKET):
            _client.make_bucket(settings.BUCKET)
            print(f"[storage] bucket '{settings.BUCKET}' cree", flush=True)
    except Exception as exc:
        print(f"[storage] MinIO injoignable ({exc}) -- demarre MinIO sur :9000", flush=True)


def put(key, data, content_type):
    _client.put_object(settings.BUCKET, key, io.BytesIO(data), length=len(data),
                       content_type=content_type or "application/octet-stream")


def get(bucket, key):
    return _client.get_object(bucket, key).read()
