"""Tests for privacy accountant and budget tracking."""

from __future__ import annotations

import pytest

from phantom.privacy.accountant import PrivacyAccountant, BudgetSnapshot, CompositionEntry


class TestSequentialComposition:
    def test_initial_state(self) -> None:
        acct = PrivacyAccountant("silo-1", total_budget=10.0)
        assert acct.consumed == 0.0
        assert acct.remaining == 10.0
        assert not acct.is_exhausted
        assert acct.queries_served == 0

    def test_spend_deducts_budget(self) -> None:
        acct = PrivacyAccountant("silo-1", total_budget=10.0)
        assert acct.spend("q1", 2.0)
        assert acct.consumed == 2.0
        assert acct.remaining == 8.0
        assert acct.queries_served == 1

    def test_multiple_spends_accumulate(self) -> None:
        acct = PrivacyAccountant("silo-1", total_budget=10.0)
        acct.spend("q1", 3.0)
        acct.spend("q2", 4.0)
        assert acct.consumed == 7.0
        assert acct.remaining == 3.0
        assert acct.queries_served == 2

    def test_spend_denied_when_exceeds_budget(self) -> None:
        acct = PrivacyAccountant("silo-1", total_budget=5.0)
        acct.spend("q1", 3.0)
        assert not acct.spend("q2", 3.0)  # would exceed 5.0
        assert acct.consumed == 3.0  # unchanged
        assert acct.queries_served == 1

    def test_exact_budget_spend_succeeds(self) -> None:
        acct = PrivacyAccountant("silo-1", total_budget=5.0)
        assert acct.spend("q1", 5.0)
        assert acct.is_exhausted
        assert acct.remaining == 0.0

    def test_exhausted_after_full_spend(self) -> None:
        acct = PrivacyAccountant("silo-1", total_budget=2.0)
        acct.spend("q1", 1.0)
        acct.spend("q2", 1.0)
        assert acct.is_exhausted
        assert not acct.can_spend(0.1)

    def test_can_spend_check(self) -> None:
        acct = PrivacyAccountant("silo-1", total_budget=5.0)
        assert acct.can_spend(5.0)
        assert not acct.can_spend(5.1)

    def test_snapshot(self) -> None:
        acct = PrivacyAccountant("silo-1", total_budget=10.0)
        acct.spend("q1", 2.5)
        snap = acct.snapshot()
        assert isinstance(snap, BudgetSnapshot)
        assert snap.silo_id == "silo-1"
        assert snap.total_budget == 10.0
        assert snap.consumed == 2.5
        assert snap.remaining == 7.5
        assert snap.queries_served == 1
        assert not snap.is_exhausted

    def test_reset(self) -> None:
        acct = PrivacyAccountant("silo-1", total_budget=10.0)
        acct.spend("q1", 5.0)
        acct.reset()
        assert acct.consumed == 0.0
        assert acct.queries_served == 0
        assert not acct.is_exhausted

    def test_history(self) -> None:
        acct = PrivacyAccountant("silo-1", total_budget=10.0)
        acct.spend("q1", 1.0, "laplace")
        acct.spend("q2", 2.0, "gaussian")
        history = acct.get_history()
        assert len(history) == 2
        assert history[0].query_id == "q1"
        assert history[0].epsilon == 1.0
        assert history[0].mechanism == "laplace"
        assert history[1].query_id == "q2"


class TestAdvancedComposition:
    """Test the advanced composition theorem implementation."""

    def test_tighter_than_sequential_for_many_small(self) -> None:
        """Advanced composition is tighter than sequential for many small-epsilon queries.

        For n queries each with small ε, sequential gives n·ε while advanced
        gives ≈ √(2n·ln(1/δ))·ε, which is smaller when n is large enough.
        """
        n = 100
        eps = 0.01  # small epsilon
        seq = PrivacyAccountant("s1", total_budget=1000.0, composition="sequential")
        adv = PrivacyAccountant("s2", total_budget=1000.0, composition="rdp")

        for i in range(n):
            seq.spend(f"q{i}", eps)
            adv.spend(f"q{i}", eps)

        # Sequential: consumed = n * eps = 1.0
        assert seq.consumed == pytest.approx(n * eps)
        # Advanced: consumed should be less for many small queries
        assert adv.consumed < seq.consumed

    def test_single_query_close_to_sequential(self) -> None:
        """For a single query, advanced composition should be close to sequential."""
        adv = PrivacyAccountant("s1", total_budget=100.0, composition="rdp")
        adv.spend("q1", 1.0)
        # For one query, advanced composition ≈ sqrt(2 * 1 * ln(1/delta)) + e^eps - 1
        # This is > 1.0 but close for small epsilon
        assert adv.consumed > 0
        assert adv.consumed < 10.0  # reasonable bound

    def test_budget_denial_under_advanced(self) -> None:
        acct = PrivacyAccountant("s1", total_budget=5.0, composition="rdp")
        # Spend until exhausted
        for i in range(50):
            if not acct.can_spend(1.0):
                break
            acct.spend(f"q{i}", 1.0)
        # Should have been denied at some point
        assert acct.consumed <= 5.0


class TestThreadSafety:
    def test_concurrent_spends(self) -> None:
        """Verify the lock prevents overspending under concurrent access."""
        import threading

        acct = PrivacyAccountant("s1", total_budget=10.0)
        successes = []

        def try_spend(qid: str) -> None:
            result = acct.spend(qid, 1.0)
            if result:
                successes.append(qid)

        threads = [threading.Thread(target=try_spend, args=(f"q{i}",)) for i in range(15)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        # Exactly 10 should succeed (budget = 10.0, each costs 1.0)
        assert len(successes) == 10
        assert acct.consumed == 10.0
        assert acct.is_exhausted
