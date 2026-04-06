"""Shared test configuration."""

from __future__ import annotations

import pytest


@pytest.fixture(autouse=True)
def _reset_db_engine():
    """Ensure each test gets a fresh DB engine."""
    yield
    import phantom.db.engine as eng
    eng._engine = None
