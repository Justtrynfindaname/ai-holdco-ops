import pytest
from levered import DEALS, LeveredDeal, annual_debt_service, decline_path, guaranty_fee, max_price, run


def test_debt_service_matches_annuity():
    # $1,000k at 10.25% over 120 months = $13.354k a month
    assert annual_debt_service(1000) / 12 == pytest.approx(13.354, abs=0.001)


def test_guaranty_fee_tiers():
    assert guaranty_fee(600) == pytest.approx(13.5)
    assert guaranty_fee(1000) == pytest.approx(26.25)
    assert guaranty_fee(2000) == pytest.approx(35 + 18.75)


def test_equity_is_ten_percent_of_project():
    r = run(DEALS[0])
    assert r["cash_in"] - r["service"] / 2 == pytest.approx(r["loan"] / 9)


def test_max_price_is_the_boundary():
    for d in DEALS:
        p = max_price(d)
        assert run(d, p - 1)["ok"] and not run(d, p + 1)["ok"]


def test_hopeless_deal_has_no_price():
    assert max_price(LeveredDeal("x", 100, 10, 500, 50, 0.5)) == 0


def test_decline_path_flat_and_shrinking():
    d = DEALS[0]
    assert decline_path(d, 0.0) == pytest.approx([run(d)["base"]] * 10)
    # one year at -20% is the standard downside case
    assert decline_path(d, 0.20)[0] == pytest.approx(run(d)["down"])
