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
    r = underwrite(Deal("x", "proofreading", ask=150, sde=49, revenue=64.4, owner_hours=hours), cap=125, ai_adjust=False)
    assert r.base_cash == pytest.approx(base, abs=0.01)
    assert r.stressed_cash == pytest.approx(stressed, abs=0.01)
    assert r.ceiling == pytest.approx(ceiling, abs=0.01)


def test_t031_wp_plugin_ceiling_about_70k():
    r = underwrite(Deal("x", "wp plugin", ask=80, sde=35.5, revenue=37.4), cap=125, ai_adjust=False)
    assert r.base_cash == pytest.approx(23.7, abs=0.05)
    assert r.stressed_cash == pytest.approx(16.0, abs=0.5)
    assert r.ceiling == pytest.approx(70, abs=1)


def test_t031_flyer_cap_bound():
    r = underwrite(Deal("x", "flyer", ask=120, sde=56.6, revenue=77.0), cap=125, ai_adjust=False)
    assert r.base_cash == pytest.approx(44.8, abs=0.05)
    assert r.stressed_cash == pytest.approx(29.4, abs=0.1)
    assert r.ceiling > 125


def test_backtest_verdict_agreement():
    """Manual verdicts predate AUTH-16 and the AI factor: compare on old terms."""
    rows = load_deals(str(HERE / "deals_backtest.csv"))
    old = lambda d: underwrite(d, cap=125, ai_adjust=False).verdict
    mismatches = [(d.deal_id, expected, old(d)) for d, expected in rows if old(d) != expected]
    agreement = 1 - len(mismatches) / len(rows)
    print("mismatches:", mismatches)
    assert agreement >= 0.90, mismatches


def test_high_ai_risk_is_priced_not_excluded():
    r = underwrite(Deal("x", "ai copy tool", ask=50, sde=60, recurring_share=1.0, ai_risk="high"))
    assert r.verdict == "CONDITIONAL"
    assert r.ceiling == underwrite(Deal("x", "a", ask=50, sde=60, ai_risk="high")).ceiling
    assert r.ceiling <= 2.0 * 60 - 25


def test_unknown_ai_risk_cannot_pass():
    d = Deal("x", "clean saas", ask=50, sde=60, recurring_share=1.0)
    assert underwrite(d).verdict == "CONDITIONAL"
    d.ai_risk = "low"
    assert underwrite(d).verdict == "PASS"


def test_medium_ai_risk_lowers_ceiling():
    low = underwrite(Deal("x", "a", ask=100, sde=50, revenue=60, ai_risk="low"))
    med = underwrite(Deal("x", "a", ask=100, sde=50, revenue=60, ai_risk="medium"))
    assert med.ceiling < low.ceiling


def test_ai_risk_scoring():
    from underwrite import ai_risk_from_answers as f
    assert f(True, True, False, False, False) == "high"
    assert f(False, True, False, False, False) == "medium"
    assert f(False, False, True, True, False) == "low"


def test_default_cap_is_300k():
    r = underwrite(Deal("x", "big", ask=290, sde=120, recurring_share=1.0, ai_risk="low"))
    assert not any("over cap" in x for x in r.reasons)
