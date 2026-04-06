"""Federated query protocol — broadcast, collect, merge."""

from __future__ import annotations

import uuid
from dataclasses import dataclass

import structlog

from phantom.config import PhantomConfig
from phantom.federation.aggregator import AggregatedResult, ResultAggregator
from phantom.silo.data_silo import NoisedSearchResult
from phantom.silo.manager import SiloManager

logger = structlog.get_logger()


@dataclass
class FederatedQueryResult:
    """Complete result of a federated RAG query."""

    query_id: str
    query_text: str
    results: list[AggregatedResult]
    silos_queried: int
    silos_responded: int
    silos_exhausted: int
    epsilon_per_silo: float
    total_epsilon_spent: float


@dataclass
class SiloResponse:
    """Response from a single silo."""

    silo_id: str
    results: list[NoisedSearchResult]
    budget_exhausted: bool = False


class FederatedQueryProtocol:
    """Orchestrates federated queries across all active silos.

    Protocol:
    1. Encode query text to embedding
    2. Broadcast query embedding to all active silos
    3. Each silo: local top-k search → add DP noise → return noised embeddings
    4. Aggregator: merge results across silos, re-rank using noised similarity
    5. Return top-k global results with metadata
    """

    def __init__(self, silo_manager: SiloManager, config: PhantomConfig) -> None:
        self.silo_manager = silo_manager
        self.config = config
        self.aggregator = ResultAggregator()

    def query(
        self,
        query_text: str,
        epsilon: float | None = None,
        top_k: int | None = None,
        silo_ids: list[str] | None = None,
    ) -> FederatedQueryResult:
        """Execute a federated query across silos.

        Args:
            query_text: The search query.
            epsilon: Per-silo epsilon budget for this query. Defaults to config min.
            top_k: Global top-k results to return. Defaults to config.
            silo_ids: Specific silos to query. None = all active silos.
        """
        query_id = str(uuid.uuid4())[:12]
        eps = epsilon or self.config.privacy.min_epsilon
        k = top_k or self.config.global_top_k

        # Encode query
        embedding_model = self.silo_manager.embedding_model
        query_embedding = embedding_model.encode_single(query_text)

        # Determine target silos
        if silo_ids:
            target_silos = [self.silo_manager.get_silo(sid) for sid in silo_ids]
        else:
            target_silos = self.silo_manager.active_silos()

        if not target_silos:
            logger.warning("federation.no_active_silos")
            return FederatedQueryResult(
                query_id=query_id,
                query_text=query_text,
                results=[],
                silos_queried=0,
                silos_responded=0,
                silos_exhausted=0,
                epsilon_per_silo=eps,
                total_epsilon_spent=0.0,
            )

        # Broadcast to all silos and collect responses
        responses: list[SiloResponse] = []
        exhausted_count = 0

        for silo in target_silos:
            noised_results = silo.local_search(
                query_embedding=query_embedding,
                query_id=query_id,
                epsilon=eps,
            )

            if not noised_results and silo.accountant.is_exhausted:
                responses.append(SiloResponse(
                    silo_id=silo.silo_id,
                    results=[],
                    budget_exhausted=True,
                ))
                exhausted_count += 1
            else:
                responses.append(SiloResponse(
                    silo_id=silo.silo_id,
                    results=noised_results,
                ))

        # Aggregate results across silos
        all_noised: list[NoisedSearchResult] = []
        responded = 0
        for resp in responses:
            if resp.results:
                all_noised.extend(resp.results)
                responded += 1

        aggregated = self.aggregator.aggregate(
            query_embedding=query_embedding,
            noised_results=all_noised,
            top_k=k,
        )

        total_eps = eps * responded

        logger.info(
            "federation.query_complete",
            query_id=query_id,
            silos_queried=len(target_silos),
            silos_responded=responded,
            results=len(aggregated),
            total_epsilon=total_eps,
        )

        return FederatedQueryResult(
            query_id=query_id,
            query_text=query_text,
            results=aggregated,
            silos_queried=len(target_silos),
            silos_responded=responded,
            silos_exhausted=exhausted_count,
            epsilon_per_silo=eps,
            total_epsilon_spent=total_eps,
        )

    def query_with_content(
        self,
        query_text: str,
        epsilon: float | None = None,
        top_k: int | None = None,
    ) -> FederatedQueryResult:
        """Query and resolve document content from silos for display.

        NOTE: In production, content resolution would go through a secure channel.
        Here we resolve locally for demonstration.
        """
        result = self.query(query_text, epsilon, top_k)

        for r in result.results:
            silo = self.silo_manager.get_silo(r.silo_id)
            content = silo.get_document_content(r.doc_id)
            if content:
                r.content = content

        return result
