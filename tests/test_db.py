"""Tests for database persistence layer."""

from __future__ import annotations

import pytest

from phantom.config import DatabaseSettings
from phantom.db.engine import get_engine, init_db, get_session_factory
from phantom.db.persistence import BudgetPersistence


@pytest.fixture
async def persistence(tmp_path):
    """Create a BudgetPersistence backed by a temp SQLite DB."""
    db_path = tmp_path / "test.db"
    settings = DatabaseSettings(url=f"sqlite+aiosqlite:///{db_path}")
    await init_db(settings=settings)
    factory = get_session_factory(settings=settings)
    yield BudgetPersistence(factory)
    # Reset the global engine so the next test gets a fresh one
    import phantom.db.engine as eng
    eng._engine = None


@pytest.mark.asyncio
async def test_record_and_restore_spend(persistence: BudgetPersistence) -> None:
    await persistence.record_spend(
        silo_id="s1",
        query_id="q1",
        epsilon_spent=1.0,
        cumulative_epsilon=1.0,
        delta=1e-5,
        mechanism="laplace",
    )
    await persistence.record_spend(
        silo_id="s1",
        query_id="q2",
        epsilon_spent=2.0,
        cumulative_epsilon=3.0,
        delta=1e-5,
        mechanism="laplace",
    )
    cumulative = await persistence.get_silo_cumulative("s1")
    assert cumulative == 3.0


@pytest.mark.asyncio
async def test_restore_empty_silo(persistence: BudgetPersistence) -> None:
    cumulative = await persistence.get_silo_cumulative("nonexistent")
    assert cumulative == 0.0


@pytest.mark.asyncio
async def test_restore_budgets_multi_silo(persistence: BudgetPersistence) -> None:
    await persistence.record_spend("s1", "q1", 1.0, 1.0, 1e-5, "laplace")
    await persistence.record_spend("s2", "q1", 2.0, 2.0, 1e-5, "laplace")
    budgets = await persistence.restore_budgets(["s1", "s2", "s3"])
    assert budgets["s1"] == 1.0
    assert budgets["s2"] == 2.0
    assert budgets["s3"] == 0.0


@pytest.mark.asyncio
async def test_record_query(persistence: BudgetPersistence) -> None:
    # Should not raise
    await persistence.record_query(
        query_id="q1",
        query_text="test query",
        epsilon_per_silo=1.0,
        silos_queried=5,
        silos_exhausted=0,
        results_returned=10,
    )
