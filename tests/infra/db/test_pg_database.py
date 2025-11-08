"""Integration tests for pg_database.py

Validates that the PostgreSQL engine and session factory are correctly configured and can execute SQL.
"""
import pytest
from sqlalchemy import text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session
from infra.db.pg_database import engine, session_factory


def test_engine_is_postgres_engine():
    assert isinstance(engine, Engine)
    assert engine.dialect.name == "postgresql"


def test_session_factory_produces_session():
    session = session_factory()
    assert isinstance(session, Session)
    session.close()


def test_session_can_execute_sql():
    session = session_factory()
    try:
        result = session.execute(text("SELECT 1"))
        assert result.scalar() == 1
    finally:
        session.close()
