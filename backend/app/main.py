"""ScamAlert FastAPI Application Entrypoint."""

import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
from sqlalchemy import text
from app.api.v1.router import api_router
from app.core.config import settings
from app.core.database import Base, engine
from app.core.exceptions import register_exception_handlers
from app.models import *  # Import all 16 models to register metadata


def _sync_missing_columns(sync_conn) -> None:
    """Idempotently add newly introduced columns on existing dev tables without dropping data."""
    dialect = sync_conn.dialect.name
    alter_columns = [
        ("alerts", "severity", "VARCHAR(40) NOT NULL DEFAULT 'advisory'"),
        ("alerts", "lifecycle_status", "VARCHAR(30) NOT NULL DEFAULT 'published'"),
        ("alerts", "evidence_summary", "TEXT"),
        ("alerts", "recommended_actions", "JSON NOT NULL DEFAULT '[]'"),
        ("alerts", "source_info", "VARCHAR(255) NOT NULL DEFAULT 'ScamAlert Intelligence Desk'"),
        ("alerts", "approved_by", "VARCHAR(36)"),
        ("alerts", "published_at", "DATETIME"),
        ("alerts", "updated_at", "DATETIME"),
        ("user_preferences", "min_severity", "VARCHAR(40) NOT NULL DEFAULT 'advisory'"),
        ("user_preferences", "quiet_hours_start", "VARCHAR(10)"),
        ("user_preferences", "quiet_hours_end", "VARCHAR(10)"),
        ("reports", "embedding", "JSON"),
        ("reports", "evidence_url", "VARCHAR(512)"),
        ("reports", "metadata_json", "JSON"),
        ("analysis_results", "classification_label", "VARCHAR(50)"),
        ("analysis_results", "confidence_disclaimer", "TEXT"),
        ("analysis_results", "evidence_completeness", "FLOAT"),
        ("analysis_results", "evidence_sources", "JSON"),
    ]
    for table, col, ddl in alter_columns:
        if dialect == "sqlite":
            rows = sync_conn.execute(text(f"PRAGMA table_info({table})")).fetchall()
            existing = {r[1] for r in rows}
            if existing and col not in existing:
                sync_conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {col} {ddl}"))
        else:
            pg_ddl = ddl.replace("DATETIME", "TIMESTAMPTZ")
            sync_conn.execute(text(f"ALTER TABLE {table} ADD COLUMN IF NOT EXISTS {col} {pg_ddl}"))


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan event handler to ensure database schema and upload directories exist on startup."""
    # Ensure upload directory exists
    os.makedirs(f"{settings.UPLOAD_DIR}/screenshots", exist_ok=True)

    # Initialize tables & preserve existing data across schema upgrades
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        await conn.run_sync(_sync_missing_columns)

    yield

    # Clean shutdown
    await engine.dispose()


# Initialize Rate Limiter
limiter = Limiter(key_func=get_remote_address, default_limits=["120/minute"])

app = FastAPI(
    title=settings.PROJECT_NAME,
    description=(
        "Community-Powered Digital Fraud Intelligence & Early Warning System. "
        "Provides semantic duplicate detection, campaign correlation graphs, "
        "and explainable threat scoring across Web and Mobile applications."
    ),
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url=f"{settings.API_V1_STR}/docs",
    redoc_url=f"{settings.API_V1_STR}/redoc",
    lifespan=lifespan,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Cross-Origin Resource Sharing (CORS) Middleware
if settings.CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin) for origin in settings.CORS_ORIGINS],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

# Register RFC 7807 Exception Handlers
register_exception_handlers(app)

# Include v1 API routes
app.include_router(api_router, prefix=settings.API_V1_STR)

# Serve uploaded evidence files securely
if os.path.exists(settings.UPLOAD_DIR):
    app.mount(f"/{settings.UPLOAD_DIR}", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")


@app.get("/", tags=["Root"])
async def root():
    """Root redirect and basic system status."""
    return {
        "message": "Welcome to ScamAlert API",
        "documentation": f"{settings.API_V1_STR}/docs",
        "health": f"{settings.API_V1_STR}/health",
        "version": settings.VERSION,
    }
