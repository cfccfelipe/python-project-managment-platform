"""Main application entry point for the Project Management Platform API."""

import logging
from collections.abc import Awaitable, Callable
from os import getenv

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware

from apps.api.v1.routes import (
    auth,
    document_routes,
    project_invite,
    projects_routes,
    reference_routes,
)

# ✅ Configure logging
logging.basicConfig(level=logging.INFO)
logger: logging.Logger = logging.getLogger("uvicorn.error")

# ✅ Conditional Swagger docs (only in dev)
ENV: str = getenv("ENV", "prod")
show_docs: bool = ENV == "dev"

app: FastAPI = FastAPI(
    title="Project Management Platform API",
    version="1.0.0",
    description="API de autenticación con FastAPI, SQLAlchemy y JWT",
    docs_url="/docs" if show_docs else None,
    redoc_url="/redoc" if show_docs else None,
)


# ✅ Healthcheck endpoint
@app.get("/", response_model=dict)
def root() -> dict[str, str]:
    """Check health."""
    return {"message": "API is running"}


# ✅ Route registration
app.include_router(document_routes.router, tags=["Documents"])
app.include_router(auth.router, prefix="/auth", tags=["Auth"])
app.include_router(projects_routes.router, tags=["Projects"])
app.include_router(reference_routes.router, tags=["Reference"])
app.include_router(project_invite.router, tags=["Invite"])

# ✅ Secure CORS configuration
allowed_origins: list[str] = ["*"]  # if ENV == "dev" else ["https://yourdomain.com"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)


# ✅ Request logging middleware
@app.middleware("http")
async def log_requests(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    """Logger all requests."""
    logger.info(f"📥 {request.method} {request.url}")
    response: Response = await call_next(request)
    logger.info(f"📤 {response.status_code} {request.url}")
    return response
