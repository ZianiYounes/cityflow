"""Couche services : envoi d'un fichier vers MinIO + enregistrement de la reference."""
import uuid
from config.database import SessionLocal
from clients import object_storage_client as store
from repositories import file_repository as repo
from schemas.file_schema import file_out


def upload(owner_id, kind, filename, content_type, data):
    key = f"{kind}/{uuid.uuid4().hex}_{filename}"
    store.put(key, data, content_type)                      # binaire -> MinIO
    with SessionLocal() as s:
        row = repo.save(s, owner_id, kind, store.settings.BUCKET, key,
                        content_type, len(data))            # reference -> base
        return file_out(row)


def list_files():
    with SessionLocal() as s:
        return [file_out(r) for r in repo.all_files(s)]


def get_meta(file_id):
    with SessionLocal() as s:
        r = repo.get(s, file_id)
        if not r:
            return None
        meta = file_out(r)
        meta["download_url"] = f"/v1/files/{r.id}/download"
        return meta


def download(file_id):
    with SessionLocal() as s:
        r = repo.get(s, file_id)
        if not r:
            return None
        return store.get(r.bucket, r.object_key), r.content_type
