"""EXP-05 prototype: annual price-review planner for recurring field-service clients.

Input: CSV of recurring jobs (as exported from a field-service tool such as Jobber).
Output: which clients are due a price review, the proposed new price, the notice date,
the yearly revenue gain (base case) and the same gain after a churn shock (downside case),
plus a short notice letter per client for the owner to edit and send.

No API calls here: this is the offline core. The Jobber connector is the next gate
(see README), because it depends on whether the public API can change prices on
future visits of a recurring job.
"""
from __future__ import annotations

import csv
import sys
from dataclasses import dataclass
from datetime import date, timedelta


@dataclass
class Job:
    client: str
    job_id: str
    price: float            # price per visit today
    visits_per_year: float
    last_increase: date     # date of the last price change (or job start)


@dataclass
class Policy:
    months_between_reviews: int = 12
    pct: float = 0.05             # default increase
    min_increase: float = 2.0     # never raise by less than this per visit
    round_to: float = 1.0         # round new prices up to whole units
    notice_days: int = 45         # days of notice before the new price applies
    churn_downside: float = 0.08  # share of reviewed clients assumed lost in the downside case


@dataclass
class Review:
    job: Job
    new_price: float
    notice_on: date
    effective_on: date
    gain_per_year: float


def _round_up(x: float, step: float) -> float:
    n = -(-x // step)  # ceiling division
    return round(n * step, 2)


def _add_months(d: date, months: int) -> date:
    y, m = divmod(d.month - 1 + months, 12)
    year, month = d.year + y, m + 1
    day = min(d.day, [31, 29 if year % 4 == 0 and (year % 100 or year % 400 == 0) else 28,
                      31, 30, 31, 30, 31, 31, 30, 31, 30, 31][month - 1])
    return date(year, month, day)


def plan(jobs: list[Job], today: date, policy: Policy = Policy(), horizon_days: int = 90) -> list[Review]:
    """Jobs whose review falls due within the horizon, ordered by notice date."""
    out = []
    for j in jobs:
        due = _add_months(j.last_increase, policy.months_between_reviews)
        effective = max(due, today + timedelta(days=policy.notice_days))
        if (effective - today).days > horizon_days:
            continue
        raw = max(j.price * (1 + policy.pct), j.price + policy.min_increase)
        new = _round_up(raw, policy.round_to)
        out.append(Review(j, new, effective - timedelta(days=policy.notice_days), effective,
                          round((new - j.price) * j.visits_per_year, 2)))
    return sorted(out, key=lambda r: (r.notice_on, r.job.client))


def summary(reviews: list[Review], policy: Policy = Policy()) -> dict:
    """Base case = every reviewed client stays; downside = churn_downside of their revenue lost."""
    gain = sum(r.gain_per_year for r in reviews)
    at_risk = sum(r.new_price * r.job.visits_per_year for r in reviews)
    downside = gain - policy.churn_downside * at_risk
    return {"clients": len(reviews), "base_gain": round(gain, 2), "downside_gain": round(downside, 2)}


def letter(r: Review, business: str) -> str:
    return (f"Hi {r.job.client},\n\nThank you for trusting {business} with your service. "
            f"Our costs for labor, fuel and materials have gone up, so from {r.effective_on:%B %d, %Y} "
            f"your visit price will change from ${r.job.price:,.2f} to ${r.new_price:,.2f}. "
            f"Nothing else about your service changes. If you have any questions, just reply to this message.\n\n"
            f"Thank you,\n{business}")


def load(path: str) -> list[Job]:
    with open(path, newline="") as f:
        return [Job(r["client"], r["job_id"], float(r["price"]), float(r["visits_per_year"]),
                    date.fromisoformat(r["last_increase"])) for r in csv.DictReader(f)]


if __name__ == "__main__":
    jobs = load(sys.argv[1])
    today = date.fromisoformat(sys.argv[2]) if len(sys.argv) > 2 else date.today()
    reviews = plan(jobs, today)
    for r in reviews:
        print(f"{r.notice_on}  {r.job.client:<22} ${r.job.price:>7.2f} -> ${r.new_price:>7.2f}  "
              f"from {r.effective_on}  +${r.gain_per_year:,.0f}/yr")
    print(summary(reviews))
