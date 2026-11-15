"""ScamAlert FastAPI Application Entrypoint."""

import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
from app.api.v1.router import api_router
from app.core.config import settings
from app.core.database import Base, engine
from app.core.exceptions import register_exception_handlers
from app.models import *  # Import all 16 models to register metadata


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan event handler to ensure database schema and upload directories exist on startup."""
    # Ensure upload directory exists
    os.makedirs(f"{settings.UPLOAD_DIR}/screenshots", exist_ok=True)

    # Initialize tables if using SQLite or in dev environment
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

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
