"""Database connection, SQLAlchemy async session engine, and declarative base."""

import logging
import socket
from typing import AsyncGenerator
from urllib.parse import urlparse
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import declarative_base
from app.core.config import settings

logger = logging.getLogger("scamalert.database")


def is_local_port_open(host: str, port: int, timeout: float = 0.5) -> bool:
    """Check if target network port is currently open."""
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def get_effective_database_url() -> str:
    """Return configured DATABASE_URL, or fall back to local SQLite if PostgreSQL is not running."""
    url = settings.DATABASE_URL
    # If targeting localhost/127.0.0.1 PostgreSQL and port is not accessible, fallback to SQLite
    if ("localhost" in url or "127.0.0.1" in url) and ("postgres" in url):
        parsed = urlparse(url)
        port = parsed.port or 5432
        host = parsed.hostname or "localhost"
        if not is_local_port_open(host, port):
            fallback_url = "sqlite+aiosqlite:///./scamalert_dev.db"
            print(
                f"[ScamAlert DB] INFO: PostgreSQL is not running on {host}:{port}. "
                f"Automatically using local SQLite fallback database ({fallback_url}) so the application runs with zero setup!"
            )
            return fallback_url
    return url


effective_db_url = get_effective_database_url()

connect_args = {}
if effective_db_url.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

# Async engine
engine = create_async_engine(
    effective_db_url,
    echo=False,
    future=True,
    connect_args=connect_args,
)

# Async session factory
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
    autocommit=False,
)

Base = declarative_base()


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency yielding an asynchronous SQLAlchemy database session."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
