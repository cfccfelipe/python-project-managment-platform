"""Integration tests for Alembic migrations using the configured PostgreSQL database."""

import os
import subprocess
from infra.config.bunddle import settings


def test_alembic_migrations_apply_cleanly_online():
    """Run Alembic migrations in online mode using the configured database."""
    db_url = settings.db.resolved_url.replace("postgresql+psycopg2://", "postgresql://")

    result = subprocess.run(
        ["alembic", "upgrade", "head"],
        env={**os.environ, "ALEMBIC_SQLALCHEMY_URL": db_url},
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, f"Alembic online migration failed:\n{result.stderr}"
