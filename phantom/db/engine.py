"""Async SQLAlchemy engine for privacy budget ledger."""

from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from phantom.config import DatabaseSettings

_engine: AsyncEngine | None = None


def get_engine(settings: DatabaseSettings | None = None) -> AsyncEngine:
    global _engine
    if _engine is None:
        s = settings or DatabaseSettings()
        _engine = create_async_engine(s.url, echo=False)
    return _engine


async def init_db(settings: DatabaseSettings | None = None) -> None:
    from phantom.db.models import Base

    engine = get_engine(settings)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


def get_session_factory(settings: DatabaseSettings | None = None) -> sessionmaker:
    engine = get_engine(settings)
    return sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
