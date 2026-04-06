"""Tests for budget policy — alerting and multi-silo management."""

from __future__ import annotations

from phantom.privacy.budget import BudgetPolicy, BudgetAlert


class TestBudgetPolicy:
    def test_register_and_spend(self) -> None:
        policy = BudgetPolicy()
        policy.register_silo("s1", total_budget=10.0)
        assert policy.request_budget("s1", "q1", 2.0)
        acct = policy.get_accountant("s1")
        assert acct.consumed == 2.0

    def test_multiple_silos(self) -> None:
        policy = BudgetPolicy()
        policy.register_silo("s1", total_budget=10.0)
        policy.register_silo("s2", total_budget=5.0)
        policy.request_budget("s1", "q1", 3.0)
        policy.request_budget("s2", "q1", 2.0)
        snaps = policy.all_snapshots()
        assert len(snaps) == 2
        consumed = {s.silo_id: s.consumed for s in snaps}
        assert consumed["s1"] == 3.0
        assert consumed["s2"] == 2.0

    def test_denied_when_exhausted(self) -> None:
        policy = BudgetPolicy()
        policy.register_silo("s1", total_budget=2.0)
        assert policy.request_budget("s1", "q1", 2.0)
        assert not policy.request_budget("s1", "q2", 0.1)

    def test_denied_when_would_exceed(self) -> None:
        policy = BudgetPolicy()
        policy.register_silo("s1", total_budget=5.0)
        assert policy.request_budget("s1", "q1", 3.0)
        assert not policy.request_budget("s1", "q2", 3.0)

    def test_warning_alert_at_70pct(self) -> None:
        policy = BudgetPolicy()
        policy.register_silo("s1", total_budget=10.0)
        policy.request_budget("s1", "q1", 7.5)
        alert = policy.check_alert("s1")
        assert alert is not None
        assert alert.level == "warning"

    def test_critical_alert_at_90pct(self) -> None:
        policy = BudgetPolicy()
        policy.register_silo("s1", total_budget=10.0)
        policy.request_budget("s1", "q1", 9.5)
        alert = policy.check_alert("s1")
        assert alert is not None
        assert alert.level == "critical"

    def test_exhausted_alert(self) -> None:
        policy = BudgetPolicy()
        policy.register_silo("s1", total_budget=2.0)
        policy.request_budget("s1", "q1", 2.0)
        alert = policy.check_alert("s1")
        assert alert is not None
        assert alert.level == "exhausted"

    def test_no_alert_below_threshold(self) -> None:
        policy = BudgetPolicy()
        policy.register_silo("s1", total_budget=10.0)
        policy.request_budget("s1", "q1", 1.0)
        assert policy.check_alert("s1") is None

    def test_active_silo_ids(self) -> None:
        policy = BudgetPolicy()
        policy.register_silo("s1", total_budget=10.0)
        policy.register_silo("s2", total_budget=1.0)
        policy.request_budget("s2", "q1", 1.0)  # exhaust s2
        active = policy.active_silo_ids()
        assert "s1" in active
        assert "s2" not in active

    def test_unknown_silo_raises(self) -> None:
        import pytest

        policy = BudgetPolicy()
        with pytest.raises(ValueError, match="No accountant registered"):
            policy.get_accountant("nonexistent")
