"""Main application entry point for the Project Management Platform API."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from apps.api.v1.routes import auth, document_routes, projects_routes, reference_routes

app = FastAPI(
    title="Project Management Platform API",
    version="1.0.0",
    description="API de autenticación con FastAPI, SQLAlchemy y JWT",
)


@app.get("/")
def root() -> dict:
    """Root endpoint for health check."""
    return {"message": "API is running"}


app.include_router(document_routes.router, tags=["Documents"])
app.include_router(auth.router, prefix="/auth", tags=["Auth"])
app.include_router(projects_routes.router, tags=["Projects"])
app.include_router(reference_routes.router, tags=["Reference"])


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # o ["*"] para desarrollo
    allow_credentials=True,
    allow_methods=["*"],  # ✅ permite GET, POST, PUT, DELETE, OPTIONS
    allow_headers=["*"],  # ✅ permite Authorization, Content-Type, etc.
)
