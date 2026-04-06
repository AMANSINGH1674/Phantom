"""SQLAlchemy models for privacy budget ledger and query log."""

from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import Boolean, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class BudgetLedgerEntry(Base):
    """Tracks per-silo privacy budget consumption."""

    __tablename__ = "budget_ledger"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    silo_id: Mapped[str] = mapped_column(String(64), index=True)
    query_id: Mapped[str] = mapped_column(String(128))
    epsilon_spent: Mapped[float] = mapped_column(Float)
    cumulative_epsilon: Mapped[float] = mapped_column(Float)
    delta: Mapped[float] = mapped_column(Float)
    mechanism: Mapped[str] = mapped_column(String(32))
    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC)
    )


class QueryLog(Base):
    """Logs federated queries for audit trail."""

    __tablename__ = "query_log"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    query_id: Mapped[str] = mapped_column(String(128), unique=True, index=True)
    query_text: Mapped[str] = mapped_column(Text)
    epsilon_per_silo: Mapped[float] = mapped_column(Float)
    silos_queried: Mapped[int] = mapped_column(Integer)
    silos_exhausted: Mapped[int] = mapped_column(Integer, default=0)
    results_returned: Mapped[int] = mapped_column(Integer)
    is_noised: Mapped[bool] = mapped_column(Boolean, default=True)
    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC)
    )
