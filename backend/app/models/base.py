"""Database Base Model, UUID generation, and portable Vector type for pgvector."""

import uuid
from datetime import datetime, timezone
from sqlalchemy import DateTime, JSON, TypeDecorator
from sqlalchemy.orm import declarative_base

try:
    import pgvector.sqlalchemy
    HAS_PGVECTOR = True
except ImportError:
    HAS_PGVECTOR = False


class VectorType(TypeDecorator):
    """Custom SQLAlchemy TypeDecorator providing native Vector(384) on PostgreSQL

    and JSON array fallback on SQLite or non-vector environments.
    """

    impl = JSON
    cache_ok = True

    def __init__(self, dim: int = 384, *args, **kwargs):
        self.dim = dim
        super().__init__(*args, **kwargs)

    def load_dialect_impl(self, dialect):
        if dialect.name == "postgresql" and HAS_PGVECTOR:
            return dialect.type_descriptor(pgvector.sqlalchemy.Vector(self.dim))
        return dialect.type_descriptor(JSON())


def utc_now() -> datetime:
    """Return timezone-aware current UTC datetime."""
    return datetime.now(timezone.utc)


def generate_uuid() -> str:
    """Generate a standard 36-character hexadecimal UUID."""
    return str(uuid.uuid4())
