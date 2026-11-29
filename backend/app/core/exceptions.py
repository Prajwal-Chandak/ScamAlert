"""Custom exceptions and RFC 7807 Problem Details error handlers."""

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException


class ScamAlertException(Exception):
    """Base exception for ScamAlert application domain errors."""

    def __init__(
        self,
        detail: str,
        status_code: int = status.HTTP_400_BAD_REQUEST,
        error_type: str = "bad_request",
        errors: Optional[List[Dict[str, Any]]] = None,
    ):
        self.detail = detail
        self.status_code = status_code
        self.error_type = error_type
        self.errors = errors or []
        super().__init__(detail)


class EntityNotFoundException(ScamAlertException):
    def __init__(self, entity_name: str, identifier: Any):
        super().__init__(
            detail=f"{entity_name} with identifier '{identifier}' was not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_type="not_found",
        )


class DuplicateEntityException(ScamAlertException):
    def __init__(self, entity_name: str, field: str = "id", value: Any = ""):
        super().__init__(
            detail=f"{entity_name} with {field} '{value}' already exists.",
            status_code=status.HTTP_409_CONFLICT,
            error_type="conflict",
        )


# Alias for backward compatibility
ResourceConflictException = DuplicateEntityException


class AuthenticationFailedException(ScamAlertException):
    def __init__(self, detail: str = "Invalid email or password."):
        super().__init__(
            detail=detail,
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_type="authentication_failed",
        )


class PermissionDeniedException(ScamAlertException):
    def __init__(self, detail: str = "You do not have permission to perform this action."):
        super().__init__(
            detail=detail,
            status_code=status.HTTP_403_FORBIDDEN,
            error_type="permission_denied",
        )


class BusinessLogicException(ScamAlertException):
    def __init__(self, detail: str):
        super().__init__(
            detail=detail,
            status_code=status.HTTP_400_BAD_REQUEST,
            error_type="business_logic_error",
        )


def register_exception_handlers(app: FastAPI) -> None:
    """Register RFC 7807 problem details exception handlers on the FastAPI application."""

    @app.exception_handler(ScamAlertException)
    async def scamalert_exception_handler(request: Request, exc: ScamAlertException):
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "type": f"https://api.scamalert.local/errors/{exc.error_type}",
                "title": exc.error_type.replace("_", " ").title(),
                "status": exc.status_code,
                "detail": exc.detail,
                "instance": request.url.path,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "errors": exc.errors,
            },
        )

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException):
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "type": "https://api.scamalert.local/errors/http_error",
                "title": "HTTP Error",
                "status": exc.status_code,
                "detail": str(exc.detail),
                "instance": request.url.path,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "errors": [],
            },
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        errors = []
        for err in exc.errors():
            loc = " -> ".join(str(l) for l in err.get("loc", []))
            errors.append({
                "field": loc,
                "message": err.get("msg", "Invalid value"),
                "type": err.get("type", "value_error"),
            })

        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "type": "https://api.scamalert.local/errors/validation_error",
                "title": "Unprocessable Entity",
                "status": status.HTTP_422_UNPROCESSABLE_ENTITY,
                "detail": "Input validation failed. See 'errors' for field-level details.",
                "instance": request.url.path,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "errors": errors,
            },
        )
