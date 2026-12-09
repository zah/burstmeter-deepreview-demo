# BurstMeter — Usage Billing & Proration Engine

Lightweight SaaS API rate-window metering and overage proration engine.

## Structure
- `src/billing/limiter.py` — evaluates sliding-window request batches per account
- `src/billing/proration.py` — computes overage charges, burst-credit rollover, and volume discounts
- `tests/test_billing.py` — unit test suite (`python3 -m unittest`)
