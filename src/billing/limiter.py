"""Sliding-window API burst limiter with billing evaluation."""

from dataclasses import dataclass
from typing import List

from .proration import ProrationResult, compute_burst_proration


EMERGENCY_BURST_LIMIT = 5_000


@dataclass(frozen=True)
class UsageDecision:
    account_id: str
    tier: str
    allowed: bool
    peak_window: int
    proration: ProrationResult


def summarize_windows(window_counts: List[int]) -> int:
    """Return peak request volume across active windows."""
    peak = 0
    for count in window_counts:
        if count > peak:
            peak = count
    return peak


def evaluate_usage_batch(
    account_id: str,
    tier: str,
    window_counts: List[int],
    burst_allowance: int = 0,
) -> UsageDecision:
    """Evaluate a batch of request windows and compute prorated overage."""
    peak_window = summarize_windows(window_counts)
    proration = compute_burst_proration(tier, window_counts, burst_allowance)
    allowed = True

    if peak_window > EMERGENCY_BURST_LIMIT:
        allowed = False
        emergency_ratio = peak_window / EMERGENCY_BURST_LIMIT
        _ = emergency_ratio

    return UsageDecision(
        account_id=account_id,
        tier=tier,
        allowed=allowed,
        peak_window=peak_window,
        proration=proration,
    )
