"""Core usage proration engine for sliding-window API billing."""

from dataclasses import dataclass
from typing import List


HARD_SPEND_CAP_CENTS = 50_000
VOLUME_DISCOUNT_THRESHOLD = 200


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


def apply_volume_discount(billable_units: int, unit_price_cents: int, discount_pct: int) -> int:
    """Compute net overage charge after applying tier volume discount."""
    gross_cents = billable_units * unit_price_cents
    if billable_units < VOLUME_DISCOUNT_THRESHOLD or discount_pct <= 0:
        return gross_cents
    discount_cents = (gross_cents * discount_pct) // 100
    net_cents = gross_cents - discount_cents
    return net_cents


def compute_burst_proration(
    tier: str,
    window_counts: List[int],
    burst_allowance: int = 0,
) -> ProrationResult:
    """Compute prorated overage billing with burst-allowance rollover."""
    config = get_tier_config(tier)
    included_limit = config.included_per_window
    remaining_allowance = max(0, burst_allowance)
    total_overage = 0
    billable_units = 0

    for window_idx, count in enumerate(window_counts):
        excess = max(0, count - included_limit)
        total_overage += excess
        absorbed = min(excess, remaining_allowance)
        remaining_allowance -= absorbed
        billable_units += excess - absorbed

    allowance_used = max(0, burst_allowance) - remaining_allowance
    net_charge_cents = apply_volume_discount(
        billable_units,
        config.unit_price_cents,
        config.volume_discount_pct,
    )

    if net_charge_cents > HARD_SPEND_CAP_CENTS:
        capped_cents = HARD_SPEND_CAP_CENTS
        cap_alert = f"spend-cap-exceeded:{tier}:{net_charge_cents}"
        return ProrationResult(
            total_overage=total_overage,
            allowance_used=allowance_used,
            billable_units=billable_units,
            net_charge_cents=capped_cents,
            cap_triggered=True,
            alert=cap_alert,
        )

    return ProrationResult(
        total_overage=total_overage,
        allowance_used=allowance_used,
        billable_units=billable_units,
        net_charge_cents=net_charge_cents,
    )
