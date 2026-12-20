import logging

from contextlib import asynccontextmanager

from fastapi import APIRouter, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware

from ovo_hack_48.api.routes import (
    campaigns,
    creators,
    matching,
    negotiation,
    replies,
)
from ovo_hack_48.matching.data_loader import MatchingData
from ovo_hack_48.api.exceptions import register_exception_handlers
from ovo_hack_48.api.middleware import request_logging_middleware

logger = logging.getLogger(__name__)

API_V1_PREFIX = "/api/v1"


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize and release shared application resources."""

    logger.info("Initializing OVO application")

    app.state.ready = False
    app.state.matching_data = MatchingData()
    app.state.ready = True

    logger.info("Matching datasets initialized successfully")

    try:
        yield

    finally:
        app.state.ready = False
        del app.state.matching_data

        logger.info("OVO application stopped")


app = FastAPI(
    title="OVO Creator Partnership API",
    description=(
        "AI-powered creator matching, reply interpretation "
        "and multi-turn partnership negotiation."
    ),
    version="1.0.0",
    lifespan=lifespan,
)
register_exception_handlers(app)
app.middleware("http")(request_logging_middleware)
# Cross-origin resource sharing.

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
    expose_headers=["X-Request-ID"],
)


# Infrastructure endpoints.

@app.get("/healthz", tags=["System"])
async def liveness_check():
    """Confirm that the application is running."""

    return {
        "status": "healthy",
    }


@app.get("/readyz", tags=["System"])
async def readiness_check(request: Request):
    """Check whether application resources are initialized."""

    state = request.app.state

    if (
        not getattr(state, "ready", False)
        or getattr(state, "matching_data", None) is None
    ):
        raise HTTPException(
            status_code=503,
            detail="Application is not ready",
        )

    return {
        "status": "ready",
    }


# Versioned business endpoints.

api_v1 = APIRouter(
    prefix=API_V1_PREFIX,
)

api_v1.include_router(campaigns.router)
api_v1.include_router(creators.router)
api_v1.include_router(matching.router)
api_v1.include_router(negotiation.router)
api_v1.include_router(replies.router)

app.include_router(api_v1)