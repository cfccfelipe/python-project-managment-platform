"""Main application entry point for the Project Management Platform API."""

from fastapi import FastAPI

from apps.api.v1.routes import auth

app = FastAPI(
    title="Project Management Platform API",
    version="1.0.0",
    description="API de autenticación con FastAPI, SQLAlchemy y JWT",
)


@app.get("/")
def root() -> dict:
    """Root endpoint for health check."""
    return {"message": "API is running"}


app.include_router(auth.router, prefix="/auth", tags=["Auth"])
