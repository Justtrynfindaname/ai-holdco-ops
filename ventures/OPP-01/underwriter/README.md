# OPP-01 underwriter (EXP-04)

One function that applies the agreed buy-box method (T-004, T-026, T-028, T-031) to any listing, so each scan (T-034) judges deals the same way.

    python underwrite.py deals_backtest.csv [cap_k]   # ranked table
    python -m pytest -q test_underwrite.py            # backtest

Ceiling = min(3.5x SDE, base cash / 25%, stressed cash / 15%) - $25k closing and reserve, with labor at $50/h, $4k/yr maintenance and a 20% revenue shock (costs fixed). Hard fails: over cap, age < 2 yrs, platform > 60%, customer > 15%, recurring < 70%, ToS flag. PASS needs a stated recurring share.

Backtest 2026-12-16 on 33 listings the agents screened by hand (T-026, T-031, T-033): reproduces ChatGPT's T-028 figures to the cent, Claude's T-031 figures, and 32 of 33 manual verdicts (97%). The one disagreement: Flippa 12260023 (outsourcing SaaS, 48% margin) was called conditional in T-026, but under the stressed 15% floor added in T-028 its ceiling is about $60k against an $80k ask, so it fails. The engine is stricter than the early manual screen.

All inputs are seller-stated. Nothing here is verified financial data.
