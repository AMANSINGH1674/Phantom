"""Budget policy — per-silo auto-shutoff and alerting."""

from __future__ import annotations

from dataclasses import dataclass

import structlog

from phantom.privacy.accountant import BudgetSnapshot, PrivacyAccountant

logger = structlog.get_logger()


@dataclass
class BudgetAlert:
    silo_id: str
    level: str  # "warning" | "critical" | "exhausted"
    consumed_pct: float
    message: str


class BudgetPolicy:
    """Manages privacy budget policies across all silos."""

    WARNING_THRESHOLD = 0.7   # 70% consumed
    CRITICAL_THRESHOLD = 0.9  # 90% consumed

    def __init__(self) -> None:
        self._accountants: dict[str, PrivacyAccountant] = {}

    def register_silo(
        self,
        silo_id: str,
        total_budget: float,
        delta: float = 1e-5,
        composition: str = "sequential",
    ) -> PrivacyAccountant:
        acct = PrivacyAccountant(
            silo_id=silo_id,
            total_budget=total_budget,
            delta=delta,
            composition=composition,
        )
        self._accountants[silo_id] = acct
        return acct

    def get_accountant(self, silo_id: str) -> PrivacyAccountant:
        if silo_id not in self._accountants:
            raise ValueError(f"No accountant registered for silo: {silo_id}")
        return self._accountants[silo_id]

    def request_budget(self, silo_id: str, query_id: str, epsilon: float, mechanism: str = "laplace") -> bool:
        """Attempt to spend epsilon on a silo. Returns False and logs if denied."""
        acct = self.get_accountant(silo_id)

        if acct.is_exhausted:
            logger.warning("budget.exhausted", silo_id=silo_id, query_id=query_id)
            return False

        if not acct.can_spend(epsilon):
            logger.warning(
                "budget.denied",
                silo_id=silo_id,
                query_id=query_id,
                requested=epsilon,
                remaining=acct.remaining,
            )
            return False

        success = acct.spend(query_id, epsilon, mechanism)
        if success:
            alert = self.check_alert(silo_id)
            if alert:
                logger.warning(
                    "budget.alert",
                    silo_id=silo_id,
                    level=alert.level,
                    consumed_pct=f"{alert.consumed_pct:.1%}",
                )
        return success

    def check_alert(self, silo_id: str) -> BudgetAlert | None:
        acct = self.get_accountant(silo_id)
        if acct.total_budget == 0:
            return None
        pct = acct.consumed / acct.total_budget

        if acct.is_exhausted:
            return BudgetAlert(silo_id, "exhausted", pct, f"Silo {silo_id} budget fully exhausted")
        elif pct >= self.CRITICAL_THRESHOLD:
            return BudgetAlert(silo_id, "critical", pct, f"Silo {silo_id} at {pct:.0%} budget")
        elif pct >= self.WARNING_THRESHOLD:
            return BudgetAlert(silo_id, "warning", pct, f"Silo {silo_id} at {pct:.0%} budget")
        return None

    def all_snapshots(self) -> list[BudgetSnapshot]:
        return [acct.snapshot() for acct in self._accountants.values()]

    def active_silo_ids(self) -> list[str]:
        """Return silo IDs that still have budget remaining."""
        return [sid for sid, acct in self._accountants.items() if not acct.is_exhausted]
