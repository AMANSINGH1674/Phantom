"""Privacy-utility tradeoff curve generator — the research contribution."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import structlog

from phantom.config import PhantomConfig
from phantom.evaluation.metrics import mean_reciprocal_rank, ndcg_at_k, precision_at_k, recall_at_k
from phantom.federation.protocol import FederatedQueryProtocol
from phantom.silo.manager import SiloManager
from phantom.silo.sample_data import EVALUATION_QUERIES

logger = structlog.get_logger()


@dataclass
class TradeoffPoint:
    """A single point on the privacy-utility Pareto curve."""

    epsilon: float
    ndcg_at_10: float
    precision_at_10: float
    recall_at_10: float
    mrr: float
    queries_evaluated: int


@dataclass
class TradeoffCurve:
    """The complete privacy-utility tradeoff analysis."""

    points: list[TradeoffPoint]
    epsilon_values: list[float]
    baseline_ndcg: float  # NDCG with no noise (epsilon=infinity)


class TradeoffAnalyzer:
    """Generates the privacy-utility tradeoff curve.

    Varies epsilon from very small (high privacy) to very large (low privacy)
    and measures retrieval quality (NDCG@10) at each level.

    This is the core research contribution of PHANTOM.
    """

    DEFAULT_EPSILONS = [0.01, 0.05, 0.1, 0.25, 0.5, 1.0, 2.0, 5.0, 10.0, 50.0]

    def __init__(self, silo_manager: SiloManager, config: PhantomConfig) -> None:
        self.silo_manager = silo_manager
        self.config = config

    def run(
        self,
        epsilon_values: list[float] | None = None,
        num_trials: int = 3,
        queries: list[dict] | None = None,
    ) -> TradeoffCurve:
        """Run the tradeoff analysis.

        For each epsilon value, runs all evaluation queries `num_trials` times
        and averages the metrics. Multiple trials account for noise variance.

        Args:
            epsilon_values: List of epsilon values to test.
            num_trials: Number of trials per epsilon (averaged to reduce noise variance).
            queries: Override evaluation queries. Defaults to EVALUATION_QUERIES.
        """
        epsilons = epsilon_values or self.DEFAULT_EPSILONS
        eval_queries = queries or EVALUATION_QUERIES

        # First: compute baseline (no noise, very large epsilon)
        baseline_ndcg = self._evaluate_at_epsilon(1000.0, eval_queries, num_trials=1)

        points: list[TradeoffPoint] = []

        for eps in epsilons:
            # Reset budgets for each epsilon test
            self._reset_all_budgets()

            point = self._evaluate_point(eps, eval_queries, num_trials)
            points.append(point)

            logger.info(
                "tradeoff.point",
                epsilon=eps,
                ndcg=f"{point.ndcg_at_10:.4f}",
                precision=f"{point.precision_at_10:.4f}",
                recall=f"{point.recall_at_10:.4f}",
            )

        return TradeoffCurve(
            points=points,
            epsilon_values=epsilons,
            baseline_ndcg=baseline_ndcg,
        )

    def _evaluate_point(
        self,
        epsilon: float,
        queries: list[dict],
        num_trials: int,
    ) -> TradeoffPoint:
        """Evaluate retrieval quality at a specific epsilon."""
        all_ndcg = []
        all_prec = []
        all_recall = []
        all_mrr = []

        for _trial in range(num_trials):
            self._reset_all_budgets()
            protocol = FederatedQueryProtocol(self.silo_manager, self.config)

            trial_ndcg = []
            trial_prec = []
            trial_recall = []
            trial_mrr = []

            for q in queries:
                result = protocol.query(q["query"], epsilon=epsilon, top_k=10)
                retrieved_ids = [r.doc_id for r in result.results]
                relevant_ids = set(q["relevant_docs"])

                trial_ndcg.append(ndcg_at_k(retrieved_ids, relevant_ids, k=10))
                trial_prec.append(precision_at_k(retrieved_ids, relevant_ids, k=10))
                trial_recall.append(recall_at_k(retrieved_ids, relevant_ids, k=10))
                trial_mrr.append(mean_reciprocal_rank(retrieved_ids, relevant_ids))

            all_ndcg.append(np.mean(trial_ndcg))
            all_prec.append(np.mean(trial_prec))
            all_recall.append(np.mean(trial_recall))
            all_mrr.append(np.mean(trial_mrr))

        return TradeoffPoint(
            epsilon=epsilon,
            ndcg_at_10=float(np.mean(all_ndcg)),
            precision_at_10=float(np.mean(all_prec)),
            recall_at_10=float(np.mean(all_recall)),
            mrr=float(np.mean(all_mrr)),
            queries_evaluated=len(queries),
        )

    def _evaluate_at_epsilon(self, epsilon: float, queries: list[dict], num_trials: int = 1) -> float:
        """Quick NDCG evaluation at a single epsilon."""
        point = self._evaluate_point(epsilon, queries, num_trials)
        return point.ndcg_at_10

    def _reset_all_budgets(self) -> None:
        """Reset all silo privacy budgets (for repeated experiments)."""
        for silo in self.silo_manager.silos.values():
            silo.accountant.reset()

    def format_curve_ascii(self, curve: TradeoffCurve, width: int = 60, height: int = 20) -> str:
        """Render the tradeoff curve as ASCII art for terminal display."""
        if not curve.points:
            return "No data points."

        lines = []
        lines.append(f"Privacy-Utility Tradeoff Curve (baseline NDCG@10: {curve.baseline_ndcg:.4f})")
        lines.append("=" * width)

        # Use log scale for epsilon
        eps_vals = [p.epsilon for p in curve.points]
        ndcg_vals = [p.ndcg_at_10 for p in curve.points]

        log_eps = [np.log10(e) for e in eps_vals]
        min_le, max_le = min(log_eps), max(log_eps)
        min_n, max_n = 0.0, max(max(ndcg_vals), curve.baseline_ndcg) * 1.1

        if max_le == min_le:
            max_le = min_le + 1
        if max_n == min_n:
            max_n = min_n + 0.1

        # Build grid
        grid = [[" "] * width for _ in range(height)]

        for p in curve.points:
            x = int((np.log10(p.epsilon) - min_le) / (max_le - min_le) * (width - 1))
            y = int((p.ndcg_at_10 - min_n) / (max_n - min_n) * (height - 1))
            y = height - 1 - y  # flip y-axis
            x = max(0, min(width - 1, x))
            y = max(0, min(height - 1, y))
            grid[y][x] = "*"

        # Render with axis labels
        for i, row in enumerate(grid):
            ndcg_label = f"{max_n - i * (max_n - min_n) / (height - 1):.2f}" if i % 4 == 0 else "    "
            lines.append(f"{ndcg_label:>5} |{''.join(row)}|")

        lines.append(f"      +{'-' * width}+")
        lines.append(f"       {'<-- high privacy':<{width//2}}{'low privacy -->':>{width//2}}")
        lines.append(f"       epsilon: {min(eps_vals):.2f} {'':>{width-30}} {max(eps_vals):.2f}")

        # Summary table
        lines.append("")
        lines.append(f"{'epsilon':>10} {'NDCG@10':>10} {'P@10':>10} {'R@10':>10} {'MRR':>10}")
        lines.append("-" * 52)
        for p in curve.points:
            lines.append(
                f"{p.epsilon:>10.3f} {p.ndcg_at_10:>10.4f} {p.precision_at_10:>10.4f} "
                f"{p.recall_at_10:>10.4f} {p.mrr:>10.4f}"
            )

        return "\n".join(lines)
