"""Information retrieval evaluation metrics."""

from __future__ import annotations

import math


def dcg_at_k(relevances: list[float], k: int) -> float:
    """Discounted Cumulative Gain at rank k."""
    dcg = 0.0
    for i, rel in enumerate(relevances[:k]):
        dcg += rel / math.log2(i + 2)  # i+2 because log2(1)=0
    return dcg


def ndcg_at_k(retrieved_ids: list[str], relevant_ids: set[str], k: int = 10) -> float:
    """Normalized Discounted Cumulative Gain at rank k.

    Args:
        retrieved_ids: Ordered list of document IDs returned by the system.
        relevant_ids: Set of ground-truth relevant document IDs.
        k: Cutoff rank.

    Returns:
        NDCG@k in [0, 1].
    """
    # Binary relevance
    relevances = [1.0 if did in relevant_ids else 0.0 for did in retrieved_ids[:k]]
    dcg = dcg_at_k(relevances, k)

    # Ideal DCG: all relevant docs ranked first
    n_rel = min(len(relevant_ids), k)
    ideal_rels = [1.0] * n_rel + [0.0] * (k - n_rel)
    idcg = dcg_at_k(ideal_rels, k)

    if idcg == 0:
        return 0.0
    return dcg / idcg


def precision_at_k(retrieved_ids: list[str], relevant_ids: set[str], k: int = 10) -> float:
    """Precision at rank k."""
    if k == 0:
        return 0.0
    hits = sum(1 for did in retrieved_ids[:k] if did in relevant_ids)
    return hits / k


def recall_at_k(retrieved_ids: list[str], relevant_ids: set[str], k: int = 10) -> float:
    """Recall at rank k."""
    if not relevant_ids:
        return 0.0
    hits = sum(1 for did in retrieved_ids[:k] if did in relevant_ids)
    return hits / len(relevant_ids)


def mean_reciprocal_rank(retrieved_ids: list[str], relevant_ids: set[str]) -> float:
    """Mean Reciprocal Rank — 1/rank of first relevant result."""
    for i, did in enumerate(retrieved_ids, start=1):
        if did in relevant_ids:
            return 1.0 / i
    return 0.0


def average_precision(retrieved_ids: list[str], relevant_ids: set[str]) -> float:
    """Average Precision for a single query."""
    if not relevant_ids:
        return 0.0
    hits = 0
    sum_precision = 0.0
    for i, did in enumerate(retrieved_ids, start=1):
        if did in relevant_ids:
            hits += 1
            sum_precision += hits / i
    return sum_precision / len(relevant_ids)
