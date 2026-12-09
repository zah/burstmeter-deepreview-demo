"""Core usage proration engine for sliding-window API billing."""

from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class TierConfig:
    included_per_window: int
    unit_price_cents: int
    volume_discount_pct: int


@dataclass(frozen=True)
class ProrationResult:
    total_overage: int
    allowance_used: int
    billable_units: int
    net_charge_cents: int
    cap_triggered: bool = False
    alert: str = ""


def get_tier_config(tier: str) -> TierConfig:
    """Resolve billing rates and included limits for a tier."""
    if tier == "starter":
        return TierConfig(included_per_window=100, unit_price_cents=15, volume_discount_pct=0)
    if tier == "pro":
        return TierConfig(included_per_window=250, unit_price_cents=10, volume_discount_pct=10)
    if tier == "enterprise":
        return TierConfig(included_per_window=500, unit_price_cents=8, volume_discount_pct=20)
    raise ValueError(f"Unknown billing tier: {tier}")


def compute_burst_proration(
    tier: str,
    window_counts: List[int],
    burst_allowance: int = 0,
) -> ProrationResult:
    """Compute flat overage billing across traffic windows."""
    config = get_tier_config(tier)
    included_limit = config.included_per_window
    total_overage = 0

    for count in window_counts:
        if count > included_limit:
            total_overage += count - included_limit

    net_charge_cents = total_overage * config.unit_price_cents
    return ProrationResult(
        total_overage=total_overage,
        allowance_used=0,
        billable_units=total_overage,
        net_charge_cents=net_charge_cents,
    )
