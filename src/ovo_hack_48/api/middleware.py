import json
import logging

from time import perf_counter
from uuid import uuid4

from fastapi import Request, Response

from ovo_hack_48.api.exceptions import (
    unexpected_exception_handler,
)


logger = logging.getLogger("uvicorn.error")


async def request_logging_middleware(
    request: Request,
    call_next,
) -> Response:
    """Attach request IDs and record HTTP request metrics."""

    request_id = uuid4().hex

    request.state.request_id = request_id

    start_time = perf_counter()

    try:
        response = await call_next(request)

    except Exception as error:
        response = await unexpected_exception_handler(
            request,
            error,
        )

    duration_ms = round(
        (perf_counter() - start_time) * 1000,
        2,
    )

    response.headers["X-Request-ID"] = request_id

    route = request.scope.get("route")

    route_path = getattr(
        route,
        "path",
        "unmatched",
    )

    log_record = {
        "request_id": request_id,
        "method": request.method,
        "route": route_path,
        "status_code": response.status_code,
        "duration_ms": duration_ms,
    }

    serialized = json.dumps(
        log_record,
        separators=(",", ":"),
    )

    if response.status_code >= 500:
        logger.error(serialized)

    elif response.status_code >= 400:
        logger.warning(serialized)

    else:
        logger.info(serialized)

    return response