"""Couche schemas : DTO des metadonnees de fichier."""
def file_out(r):
    return {"id": r.id, "owner_id": r.owner_id, "kind": r.kind, "bucket": r.bucket,
            "object_key": r.object_key, "content_type": r.content_type,
            "size_bytes": r.size_bytes}
