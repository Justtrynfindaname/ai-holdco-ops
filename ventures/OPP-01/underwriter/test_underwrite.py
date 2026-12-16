"""Backtest: the engine must reproduce documented arithmetic and verdicts."""
from pathlib import Path

import pytest

from underwrite import Deal, load_deals, underwrite

HERE = Path(__file__).parent


@pytest.mark.parametrize(
    "hours, base, stressed, ceiling",
    [  # ChatGPT T-028 audit of the proofreading SaaS (ox7klkm0w4)
        (3, 37.2, 24.32, 123.8),
        (5, 32.0, 19.12, 102.47),
        (10, 19.0, 6.12, 15.8),
    ],
)
def test_t028_proofreading_scenarios(hours, base, stressed, ceiling):
    r = underwrite(Deal("x", "proofreading", ask=150, sde=49, revenue=64.4, owner_hours=hours))
    assert r.base_cash == pytest.approx(base, abs=0.01)
    assert r.stressed_cash == pytest.approx(stressed, abs=0.01)
    assert r.ceiling == pytest.approx(ceiling, abs=0.01)


def test_t031_wp_plugin_ceiling_about_70k():
    r = underwrite(Deal("x", "wp plugin", ask=80, sde=35.5, revenue=37.4))
    assert r.base_cash == pytest.approx(23.7, abs=0.05)
    assert r.stressed_cash == pytest.approx(16.0, abs=0.5)
    assert r.ceiling == pytest.approx(70, abs=1)


def test_t031_flyer_cap_bound():
    r = underwrite(Deal("x", "flyer", ask=120, sde=56.6, revenue=77.0))
    assert r.base_cash == pytest.approx(44.8, abs=0.05)
    assert r.stressed_cash == pytest.approx(29.4, abs=0.1)
    assert r.ceiling > 125


def test_backtest_verdict_agreement():
    rows = load_deals(str(HERE / "deals_backtest.csv"))
    mismatches = [
        (d.deal_id, expected, underwrite(d).verdict)
        for d, expected in rows
        if underwrite(d).verdict != expected
    ]
    agreement = 1 - len(mismatches) / len(rows)
    print("mismatches:", mismatches)
    assert agreement >= 0.90, mismatches
