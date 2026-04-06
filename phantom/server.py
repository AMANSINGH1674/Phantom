"""FastAPI server — silo API endpoints for distributed deployment."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from phantom.config import PhantomConfig
from phantom.db.engine import get_session_factory, init_db
from phantom.db.persistence import BudgetPersistence
from phantom.federation.protocol import FederatedQueryProtocol
from phantom.silo.manager import SiloManager


class QueryRequest(BaseModel):
    query: str
    epsilon: float | None = Field(default=None, gt=0)
    top_k: int | None = Field(default=None, ge=1)
    silo_ids: list[str] | None = None


class QueryResultItem(BaseModel):
    doc_id: str
    silo_id: str
    score: float
    rank: int
    content: str = ""


class QueryResponse(BaseModel):
    query_id: str
    query: str
    results: list[QueryResultItem]
    silos_queried: int
    silos_responded: int
    silos_exhausted: int
    epsilon_per_silo: float


class BudgetStatus(BaseModel):
    silo_id: str
    total_budget: float
    consumed: float
    remaining: float
    queries_served: int
    is_exhausted: bool


# Global state (initialized via lifespan)
_config: PhantomConfig | None = None
_silo_manager: SiloManager | None = None
_protocol: FederatedQueryProtocol | None = None
_persistence: BudgetPersistence | None = None


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Initialize system on startup, cleanup on shutdown."""
    global _config, _silo_manager, _protocol, _persistence

    _config = PhantomConfig()
    _silo_manager = SiloManager(_config)
    _silo_manager.initialize()
    _silo_manager.load_sample_data()
    _protocol = FederatedQueryProtocol(_silo_manager, _config)

    # Initialize database and persistence layer
    await init_db(settings=_config.database)
    session_factory = get_session_factory(settings=_config.database)
    _persistence = BudgetPersistence(session_factory)

    # Restore budget state from previous runs
    restored = await _persistence.restore_budgets(_silo_manager.get_silo_ids())
    for silo_id, cumulative in restored.items():
        if cumulative > 0 and silo_id in _silo_manager.silos:
            acct = _silo_manager.silos[silo_id].accountant
            acct._consumed_epsilon = cumulative

    yield

    # Cleanup (if needed in future)
    _config = None
    _silo_manager = None
    _protocol = None
    _persistence = None


app = FastAPI(
    title="PHANTOM",
    description="Federated RAG with Differential Privacy",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health() -> dict:
    return {"status": "ok", "silos": _silo_manager.get_silo_ids() if _silo_manager else []}


@app.post("/query", response_model=QueryResponse)
async def query(req: QueryRequest) -> QueryResponse:
    if _protocol is None or _silo_manager is None:
        raise HTTPException(status_code=503, detail="Server not initialized")

    result = _protocol.query_with_content(
        query_text=req.query,
        epsilon=req.epsilon,
        top_k=req.top_k,
    )

    # Persist query log and budget entries
    if _persistence is not None:
        await _persistence.record_query(
            query_id=result.query_id,
            query_text=result.query_text,
            epsilon_per_silo=result.epsilon_per_silo,
            silos_queried=result.silos_queried,
            silos_exhausted=result.silos_exhausted,
            results_returned=len(result.results),
        )
        # Record per-silo budget spend
        for silo_id in _silo_manager.get_silo_ids():
            silo = _silo_manager.silos[silo_id]
            await _persistence.record_spend(
                silo_id=silo_id,
                query_id=result.query_id,
                epsilon_spent=result.epsilon_per_silo,
                cumulative_epsilon=silo.accountant.consumed,
                delta=silo.settings.delta,
                mechanism=_silo_manager.config.privacy.mechanism,
            )

    return QueryResponse(
        query_id=result.query_id,
        query=result.query_text,
        results=[
            QueryResultItem(
                doc_id=r.doc_id,
                silo_id=r.silo_id,
                score=r.noised_score,
                rank=r.rank,
                content=r.content,
            )
            for r in result.results
        ],
        silos_queried=result.silos_queried,
        silos_responded=result.silos_responded,
        silos_exhausted=result.silos_exhausted,
        epsilon_per_silo=result.epsilon_per_silo,
    )


@app.get("/budget", response_model=list[BudgetStatus])
async def budget() -> list[BudgetStatus]:
    if _silo_manager is None:
        raise HTTPException(status_code=503, detail="Server not initialized")

    return [
        BudgetStatus(
            silo_id=s.silo_id,
            total_budget=s.total_budget,
            consumed=s.consumed,
            remaining=s.remaining,
            queries_served=s.queries_served,
            is_exhausted=s.is_exhausted,
        )
        for s in _silo_manager.all_budget_snapshots()
    ]


@app.get("/silos")
async def silos() -> dict:
    if _silo_manager is None:
        raise HTTPException(status_code=503, detail="Server not initialized")

    return {
        "silos": [
            {
                "silo_id": s.silo_id,
                "name": s.name,
                "doc_count": s.doc_count,
                "budget_remaining": s.accountant.remaining,
            }
            for s in _silo_manager.silos.values()
        ],
        "total_documents": _silo_manager.total_documents(),
    }
