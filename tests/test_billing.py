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
        self.assertEqual(decision.proration.allowance_used, 0)
        self.assertEqual(decision.proration.net_charge_cents, 0)

    def test_partial_allowance_rollover(self) -> None:
        decision = evaluate_usage_batch(
            account_id="globex-pro",
            tier="pro",
            window_counts=[220, 380, 410, 410],
            burst_allowance=300,
        )
        self.assertTrue(decision.allowed)
        self.assertEqual(decision.proration.total_overage, 450)
        self.assertEqual(decision.proration.allowance_used, 300)
        self.assertEqual(decision.proration.billable_units, 150)
        self.assertEqual(decision.proration.net_charge_cents, 1500)

    def test_enterprise_volume_burst(self) -> None:
        decision = evaluate_usage_batch(
            account_id="initech-ent",
            tier="enterprise",
            window_counts=[650, 820, 930, 800],
            burst_allowance=400,
        )
        self.assertTrue(decision.allowed)
        self.assertEqual(decision.proration.total_overage, 1200)
        self.assertEqual(decision.proration.allowance_used, 400)
        self.assertEqual(decision.proration.billable_units, 800)
        self.assertEqual(decision.proration.net_charge_cents, 5120)

    def test_starter_overage(self) -> None:
        decision = evaluate_usage_batch(
            account_id="startup-free",
            tier="starter",
            window_counts=[90, 140, 180, 260],
            burst_allowance=0,
        )
        self.assertTrue(decision.allowed)
        self.assertEqual(decision.proration.total_overage, 280)
        self.assertEqual(decision.proration.allowance_used, 0)
        self.assertEqual(decision.proration.net_charge_cents, 4200)


if __name__ == "__main__":
    unittest.main()
