"""PostgreSQL engine and session factory for infrastructure-level reuse.

Initializes the SQLAlchemy engine and exposes a sessionmaker for session management
across Unit of Work, repositories, and migrations.

Usage:
    from infra.db.pg_database import engine, session_factory

    with session_factory() as session:
        session.query(...)

Design Notes:
- Uses `settings.db.resolved_url` for secure, auditable connection string resolution.
- Intended for reuse in `unit_of_work`, `repositories`, and `test` modules.
- Avoids direct exposure to service or routing layers when using Unit of Work.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from infra.config.bunddle import settings

# Resolve connection string from settings
db_settings = settings.db.resolved_url

# Create SQLAlchemy engine
engine = create_engine(db_settings, echo=True, future=True)

SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)


def session_factory() -> Session:
    """Create a new SQLAlchemy session."""
    return SessionLocal()
