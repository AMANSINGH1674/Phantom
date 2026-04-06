"""Result aggregation — merge and re-rank noised results across silos."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from phantom.silo.data_silo import NoisedSearchResult


@dataclass
class AggregatedResult:
    """A single result after cross-silo aggregation."""

    doc_id: str
    silo_id: str
    noised_score: float
    rank: int
    content: str = ""  # populated optionally after aggregation
    content_hash: str = ""


class ResultAggregator:
    """Merges and re-ranks noised search results from multiple silos.

    Re-ranking uses cosine similarity between query embedding and
    noised document embeddings — the noise is already applied by the silos.
    """

    def aggregate(
        self,
        query_embedding: np.ndarray,
        noised_results: list[NoisedSearchResult],
        top_k: int = 10,
    ) -> list[AggregatedResult]:
        """Aggregate results from multiple silos into a global ranking.

        Computes cosine similarity between query and noised embeddings,
        deduplicates by content hash, and returns top-k.
        """
        if not noised_results:
            return []

        # Normalize query
        q_norm = np.linalg.norm(query_embedding)
        if q_norm == 0:
            return []
        q = query_embedding / q_norm

        # Compute scores using noised embeddings
        scored: list[tuple[float, NoisedSearchResult]] = []
        seen_hashes: set[str] = set()

        for nr in noised_results:
            # Deduplicate by content hash
            if nr.content_hash in seen_hashes:
                continue
            seen_hashes.add(nr.content_hash)

            # Cosine similarity with noised embedding
            emb_norm = np.linalg.norm(nr.noised_embedding)
            if emb_norm == 0:
                continue
            score = float(np.dot(q, nr.noised_embedding / emb_norm))
            scored.append((score, nr))

        # Sort by score descending
        scored.sort(key=lambda x: x[0], reverse=True)

        # Take top-k
        results = []
        for rank, (score, nr) in enumerate(scored[:top_k], start=1):
            results.append(AggregatedResult(
                doc_id=nr.doc_id,
                silo_id=nr.silo_id,
                noised_score=score,
                rank=rank,
                content_hash=nr.content_hash,
            ))

        return results

    def reciprocal_rank_fusion(
        self,
        ranked_lists: list[list[NoisedSearchResult]],
        k: int = 60,
        top_k: int = 10,
    ) -> list[AggregatedResult]:
        """Alternative aggregation using Reciprocal Rank Fusion (RRF).

        RRF score = sum over lists of 1 / (k + rank_in_list).
        No query embedding needed — purely rank-based fusion.
        """
        rrf_scores: dict[str, tuple[float, NoisedSearchResult]] = {}

        for ranked_list in ranked_lists:
            for rank, nr in enumerate(ranked_list, start=1):
                key = f"{nr.silo_id}:{nr.doc_id}"
                rrf_score = 1.0 / (k + rank)
                if key in rrf_scores:
                    existing_score, existing_nr = rrf_scores[key]
                    rrf_scores[key] = (existing_score + rrf_score, existing_nr)
                else:
                    rrf_scores[key] = (rrf_score, nr)

        # Sort by RRF score
        sorted_items = sorted(rrf_scores.values(), key=lambda x: x[0], reverse=True)

        results = []
        for rank, (score, nr) in enumerate(sorted_items[:top_k], start=1):
            results.append(AggregatedResult(
                doc_id=nr.doc_id,
                silo_id=nr.silo_id,
                noised_score=score,
                rank=rank,
                content_hash=nr.content_hash,
            ))
        return results
