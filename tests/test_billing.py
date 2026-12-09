"""Unit tests for BurstMeter billing and proration."""

import unittest

from billing.limiter import evaluate_usage_batch


class TestBillingEngine(unittest.TestCase):
    def test_normal_traffic(self) -> None:
        decision = evaluate_usage_batch(
            account_id="acme-pro",
            tier="pro",
            window_counts=[180, 210, 240, 195],
            burst_allowance=200,
        )
        self.assertTrue(decision.allowed)
        self.assertEqual(decision.proration.total_overage, 0)
        self.assertEqual(decision.proration.net_charge_cents, 0)

    def test_starter_overage(self) -> None:
        decision = evaluate_usage_batch(
            account_id="startup-free",
            tier="starter",
            window_counts=[90, 140, 180, 260],
            burst_allowance=0,
        )
        self.assertEqual(decision.proration.total_overage, 280)
        self.assertEqual(decision.proration.net_charge_cents, 4200)


if __name__ == "__main__":
    unittest.main()
