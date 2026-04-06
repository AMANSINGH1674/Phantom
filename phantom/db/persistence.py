"""Budget persistence — async SQLAlchemy bridge for privacy accounting."""

from __future__ import annotations

import structlog

from phantom.db.models import BudgetLedgerEntry, QueryLog

logger = structlog.get_logger()


class BudgetPersistence:
    """Persists privacy budget entries and query logs to the database.

    Called by the server after each budget spend to maintain a durable
    audit trail across restarts.
    """

    def __init__(self, session_factory: type) -> None:
        self._session_factory = session_factory

    async def record_spend(
        self,
        silo_id: str,
        query_id: str,
        epsilon_spent: float,
        cumulative_epsilon: float,
        delta: float,
        mechanism: str,
    ) -> None:
        """Persist a single budget expenditure."""
        async with self._session_factory() as session:
            async with session.begin():
                entry = BudgetLedgerEntry(
                    silo_id=silo_id,
                    query_id=query_id,
                    epsilon_spent=epsilon_spent,
                    cumulative_epsilon=cumulative_epsilon,
                    delta=delta,
                    mechanism=mechanism,
                )
                session.add(entry)
        logger.debug(
            "db.budget_recorded",
            silo_id=silo_id,
            query_id=query_id,
            epsilon_spent=epsilon_spent,
        )

    async def record_query(
        self,
        query_id: str,
        query_text: str,
        epsilon_per_silo: float,
        silos_queried: int,
        silos_exhausted: int,
        results_returned: int,
    ) -> None:
        """Persist a federated query log entry."""
        async with self._session_factory() as session:
            async with session.begin():
                entry = QueryLog(
                    query_id=query_id,
                    query_text=query_text,
                    epsilon_per_silo=epsilon_per_silo,
                    silos_queried=silos_queried,
                    silos_exhausted=silos_exhausted,
                    results_returned=results_returned,
                )
                session.add(entry)

    async def get_silo_cumulative(self, silo_id: str) -> float:
        """Load the latest cumulative epsilon for a silo from the DB."""
        from sqlalchemy import func, select

        async with self._session_factory() as session:
            result = await session.execute(
                select(func.max(BudgetLedgerEntry.cumulative_epsilon)).where(
                    BudgetLedgerEntry.silo_id == silo_id
                )
            )
            val = result.scalar()
            return float(val) if val is not None else 0.0

    async def restore_budgets(self, silo_ids: list[str]) -> dict[str, float]:
        """Load cumulative epsilon for all silos — used on server restart."""
        budgets: dict[str, float] = {}
        for sid in silo_ids:
            budgets[sid] = await self.get_silo_cumulative(sid)
        return budgets
