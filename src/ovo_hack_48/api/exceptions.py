import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from starlette.exceptions import HTTPException


logger = logging.getLogger(__name__)


ERROR_CODES = {
    400: "BAD_REQUEST",
    401: "UNAUTHORIZED",
    403: "FORBIDDEN",
    404: "NOT_FOUND",
    405: "METHOD_NOT_ALLOWED",
    409: "CONFLICT",
    422: "VALIDATION_ERROR",
    429: "RATE_LIMITED",
    500: "INTERNAL_ERROR",
    502: "BAD_GATEWAY",
    503: "SERVICE_UNAVAILABLE",
    504: "GATEWAY_TIMEOUT",
}


def error_response(
    status: int,
    message: str,
    *,
    details: list[dict] | None = None,
    headers: dict[str, str] | None = None,
) -> JSONResponse:
    """Build a consistent API error response."""

    error = {
        "code": ERROR_CODES.get(status, "HTTP_ERROR"),
        "message": message,
        "status": status,
    }

    if details is not None:
        error["details"] = details

    return JSONResponse(
        status_code=status,
        content={"error": error},
        headers=headers,
    )


async def http_exception_handler(
    request: Request,
    exc: HTTPException,
) -> JSONResponse:
    """Handle intentional HTTP exceptions."""

    message = (
        exc.detail
        if isinstance(exc.detail, str)
        else "Request failed"
    )

    return error_response(
        status=exc.status_code,
        message=message,
        headers=exc.headers,
    )


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    """Handle invalid request parameters and bodies."""

    details = [
        {
            "field": ".".join(
                str(item) for item in error["loc"]
            ),
            "message": error["msg"],
            "type": error["type"],
        }
        for error in exc.errors()
    ]

    return error_response(
        status=422,
        message="Request validation failed",
        details=details,
    )


async def unexpected_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    """Handle unexpected application failures."""

    logger.error(
        "Unhandled application error | method=%s | type=%s",
        request.method,
        type(exc).__name__,
        exc_info=True,
    )

    return error_response(
        status=500,
        message="An unexpected error occurred",
    )


def register_exception_handlers(app: FastAPI) -> None:
    """Register application-wide exception handlers."""

    app.add_exception_handler(
        HTTPException,
        http_exception_handler,
    )

    app.add_exception_handler(
        RequestValidationError,
        validation_exception_handler,
    )

    app.add_exception_handler(
        Exception,
        unexpected_exception_handler,
    )