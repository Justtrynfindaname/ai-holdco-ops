from datetime import date
from price_review import Job, Policy, plan, summary, letter, _add_months

TODAY = date(2026, 12, 16)


def jobs():
    return [Job("A", "1", 55, 26, date(2025, 12, 1)),   # overdue -> effective = today + notice
            Job("B", "2", 48, 52, date(2026, 6, 1)),    # not due for 5+ months -> skipped
            Job("C", "3", 35, 30, date(2026, 2, 20)),   # due 2/20, notice 1/6
            Job("D", "4", 20, 10, date(2025, 1, 1))]    # min increase applies (5% = $1 < $2)


def test_due_and_dates():
    r = {x.job.client: x for x in plan(jobs(), TODAY)}
    assert set(r) == {"A", "C", "D"}
    assert r["A"].effective_on == date(2027, 1, 30) and r["A"].notice_on == TODAY
    assert r["C"].effective_on == date(2027, 2, 20) and r["C"].notice_on == date(2027, 1, 6)


def test_prices_round_up_and_minimum():
    r = {x.job.client: x for x in plan(jobs(), TODAY)}
    assert r["A"].new_price == 58      # 57.75 rounded up
    assert r["D"].new_price == 22      # min $2
    assert r["A"].gain_per_year == 78  # 3 x 26


def test_downside_below_base():
    s = summary(plan(jobs(), TODAY))
    assert s["clients"] == 3 and s["downside_gain"] < s["base_gain"]


def test_letter_has_both_prices():
    r = plan(jobs(), TODAY)[0]
    t = letter(r, "Green Co")
    assert "$55.00" in t and "$58.00" in t and "Green Co" in t


def test_add_months_end_of_month():
    assert _add_months(date(2026, 1, 31), 1) == date(2026, 2, 28)
