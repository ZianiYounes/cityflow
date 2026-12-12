import datetime
from sqlalchemy import Integer, String, DateTime, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class MediaFile(Base):
    """Metadonnees d'un fichier. Le binaire est dans MinIO, PAS en base :
    on ne stocke ici que la reference (bucket + object_key)."""
    __tablename__ = "files"
    __table_args__ = {"schema": "media"}
    id: Mapped[int] = mapped_column(primary_key=True)
    owner_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    kind: Mapped[str | None] = mapped_column(String, nullable=True)
    bucket: Mapped[str] = mapped_column(String)
    object_key: Mapped[str] = mapped_column(String)
    content_type: Mapped[str | None] = mapped_column(String, nullable=True)
    size_bytes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now())
