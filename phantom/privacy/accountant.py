"""Privacy accountant — tracks cumulative epsilon budget per silo."""

from __future__ import annotations

import math
import threading
from dataclasses import dataclass, field
from datetime import UTC, datetime


@dataclass
class BudgetSnapshot:
    """Point-in-time budget status for a silo."""

    silo_id: str
    total_budget: float
    consumed: float
    remaining: float
    queries_served: int
    is_exhausted: bool


@dataclass
class CompositionEntry:
    """A single privacy expenditure record."""

    query_id: str
    epsilon: float
    delta: float
    mechanism: str
    timestamp: datetime = field(default_factory=lambda: datetime.now(UTC))


class PrivacyAccountant:
    """Tracks privacy budget consumption per silo.

    Supports two composition modes:
    - sequential: epsilon_total = sum(epsilon_i)  (basic composition)
    - rdp: uses Renyi DP for tighter accounting under Gaussian mechanism
    """

    def __init__(
        self,
        silo_id: str,
        total_budget: float,
        delta: float = 1e-5,
        composition: str = "sequential",
    ) -> None:
        self.silo_id = silo_id
        self.total_budget = total_budget
        self.delta = delta
        self.composition = composition
        self._entries: list[CompositionEntry] = []
        self._consumed_epsilon: float = 0.0
        self._lock = threading.Lock()

    @property
    def consumed(self) -> float:
        return self._consumed_epsilon

    @property
    def remaining(self) -> float:
        return max(0.0, self.total_budget - self._consumed_epsilon)

    @property
    def is_exhausted(self) -> bool:
        return self._consumed_epsilon >= self.total_budget

    @property
    def queries_served(self) -> int:
        return len(self._entries)

    def can_spend(self, epsilon: float) -> bool:
        """Check if spending epsilon would stay within budget."""
        with self._lock:
            return self._can_spend_unlocked(epsilon)

    def _can_spend_unlocked(self, epsilon: float) -> bool:
        if self.composition == "sequential":
            return (self._consumed_epsilon + epsilon) <= self.total_budget
        elif self.composition == "rdp":
            eps_total = self._advanced_compose(
                [e.epsilon for e in self._entries] + [epsilon]
            )
            return eps_total <= self.total_budget
        return False

    def spend(self, query_id: str, epsilon: float, mechanism: str = "laplace") -> bool:
        """Record a privacy expenditure. Returns False if budget would be exceeded."""
        with self._lock:
            if not self._can_spend_unlocked(epsilon):
                return False

            entry = CompositionEntry(
                query_id=query_id,
                epsilon=epsilon,
                delta=self.delta,
                mechanism=mechanism,
            )
            self._entries.append(entry)

            if self.composition == "sequential":
                self._consumed_epsilon += epsilon
            elif self.composition == "rdp":
                self._consumed_epsilon = self._advanced_compose(
                    [e.epsilon for e in self._entries]
                )

            return True

    def snapshot(self) -> BudgetSnapshot:
        with self._lock:
            return BudgetSnapshot(
                silo_id=self.silo_id,
                total_budget=self.total_budget,
                consumed=self.consumed,
                remaining=self.remaining,
                queries_served=self.queries_served,
                is_exhausted=self.is_exhausted,
            )

    def _advanced_compose(self, epsilons: list[float]) -> float:
        """Advanced composition theorem (Dwork, Rothblum, Vadhan 2010).

        For k adaptive mechanisms each satisfying (εᵢ, δ)-DP, the composed
        mechanism satisfies (ε_total, k·δ + δ')-DP where:

            ε_total = √(2 · Σ(εᵢ²) · ln(1/δ')) + Σ(εᵢ · (e^εᵢ - 1))

        For small εᵢ (< 1), the second term ≈ Σ(εᵢ²), giving:
            ε_total ≈ √(2 · Σ(εᵢ²) · ln(1/δ')) + Σ(εᵢ²)

        We use δ' = δ (the silo-level delta) for the composition slack.
        """
        if not epsilons:
            return 0.0
        sum_sq = sum(e ** 2 for e in epsilons)
        # Second term: exact form using (e^ε - 1)
        sum_exp = sum(e * (math.expm1(e)) for e in epsilons)
        total = math.sqrt(2.0 * sum_sq * math.log(1.0 / self.delta)) + sum_exp
        return total

    def get_history(self) -> list[CompositionEntry]:
        with self._lock:
            return list(self._entries)

    def reset(self) -> None:
        """Reset accountant (for testing/experimentation)."""
        with self._lock:
            self._entries.clear()
            self._consumed_epsilon = 0.0
