"""Couche repositories : metadonnees des fichiers en base (reference MinIO)."""
from sqlalchemy import select
from models import MediaFile


def save(session, owner_id, kind, bucket, object_key, content_type, size_bytes):
    row = MediaFile(owner_id=owner_id, kind=kind, bucket=bucket, object_key=object_key,
                    content_type=content_type, size_bytes=size_bytes)
    session.add(row)
    session.commit()
    return row


def all_files(session):
    return session.execute(select(MediaFile).order_by(MediaFile.id.desc())).scalars().all()


def get(session, file_id):
    return session.get(MediaFile, file_id)
