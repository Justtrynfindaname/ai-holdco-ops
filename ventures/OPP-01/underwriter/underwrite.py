"""Acquisition screen underwriter (OPP-01, EXP-04).

Turns the manual buy-box method from T-004/T-026/T-028/T-031 into one
deterministic function, so every listing is judged the same way and a scan
(T-034) takes minutes instead of a run.

Method (all figures USD thousands, seller-stated unless verified):
  transferable cash = SDE - owner hours * 52 * labor rate - maintenance
  downside cash     = (SDE - shock * revenue) - labor - maintenance
                      (revenue falls, costs stay fixed; shown on every
                      deal with its yield at the asking price)
  bid ceiling       = min(3.5 x SDE, base cash / 25%, stressed cash / 15%)
                      - closing and reserve
  hard fails        : ask over cap, age < 2 yrs, one platform > 60% of
                      revenue, one customer > 15%, recurring < 70%,
                      ToS/regulatory flag, no positive stressed cash
  AI risk           : low / medium / high / unknown sets the shock
                      (20/35/35%) and multiple cap (3.5/3.0/2.0x, high
                      also needs a 3-yr payback on base cash); high
                      and unknown cannot PASS (CONDITIONAL at best). Default cap
                      $300k (AUTH-16).
  verdict           : PASS        ceiling >= ask, no hard fail, recurring
                                  share stated
                      CONDITIONAL ceiling >= 80% of ask and no hard fail
                      FAIL        otherwise
  availability      : sold / under offer / offline listings keep their
                      verdict but are tagged UNAVAILABLE.

Usage: python underwrite.py deals.csv  (prints a ranked table)
"""

from __future__ import annotations

import csv
import sys
from dataclasses import dataclass, field

LABOR_RATE_K = 0.050  # $50/h, in $k
MAINTENANCE_K = 4.0
CLOSING_RESERVE_K = 25.0
SDE_MULTIPLE_CAP = 3.5
BASE_YIELD_FLOOR = 0.25
STRESSED_YIELD_FLOOR = 0.15
SHOCK = 0.20
DEFAULT_MARGIN = 0.80  # used only when revenue is not stated
CONDITIONAL_BAND = 0.80
DEFAULT_CAP_K = 300.0  # AUTH-16, Will 2026-12-16

# AI-disruption risk (Will, 2026-12-16: "very concerned about SaaS ... AI
# disruption"). Each level sets the revenue shock and the SDE multiple cap.
# high = a general model already does the core job (content, templates,
# proofreading, text-to-SQL, thin AI wrappers). Not excluded (Will,
# 2026-12-16: disruption takes time), but priced for it: 35% shock, 2.0x
# SDE and a 3-year payback on base cash, and capped at CONDITIONAL so a
# person reviews it.
HIGH_RISK_PAYBACK_YEARS = 3.0
# medium = a feature AI agents or platforms could absorb: deeper shock.
# low = system of record, payments, compliance, proprietary data,
# physical-world or regulated workflow: standard terms.
# unknown = treated as medium and cannot PASS until assessed.
AI_RISK_TERMS = {
    "low": (0.20, 3.5),
    "medium": (0.35, 3.0),
    "unknown": (0.35, 3.0),
    "high": (0.35, 2.0),
}


def ai_risk_from_answers(
    core_output_is_generated_content: bool,
    general_ai_does_core_job_today: bool,
    system_of_record_or_proprietary_data: bool,
    embedded_payments_compliance_or_integrations: bool,
    revenue_declining: bool,
) -> str:
    """Score the five screening questions into low / medium / high."""
    score = (
        2 * core_output_is_generated_content
        + 2 * general_ai_does_core_job_today
        - system_of_record_or_proprietary_data
        - embedded_payments_compliance_or_integrations
        + revenue_declining
    )
    if score >= 3:
        return "high"
    if score >= 1:
        return "medium"
    return "low"


@dataclass
class Deal:
    deal_id: str
    name: str
    ask: float
    sde: float
    revenue: float | None = None
    owner_hours: float = 3.0
    age_years: float | None = None
    recurring_share: float | None = None
    top_platform_share: float | None = None
    top_customer_share: float | None = None
    tos_flag: bool = False
    status: str = "live"  # live | sold | under_offer | offline
    ai_risk: str = "unknown"  # low | medium | high | unknown


@dataclass
class Result:
    deal: Deal
    base_cash: float
    stressed_cash: float
    ceiling: float
    verdict: str
    reasons: list[str] = field(default_factory=list)
    available: bool = True

    @property
    def downside_yield_at_ask(self) -> float:
        """Downside-case cash yield if bought at the asking price, all in."""
        return self.stressed_cash / (self.deal.ask + CLOSING_RESERVE_K)

    @property
    def ceiling_to_ask(self) -> float:
        return self.ceiling / self.deal.ask if self.deal.ask else 0.0


def underwrite(deal: Deal, cap: float = DEFAULT_CAP_K, ai_adjust: bool = True) -> Result:
    """ai_adjust=False reproduces the pre-2026-12-16 method (backtest only)."""
    shock, multiple = (SHOCK, SDE_MULTIPLE_CAP)
    if ai_adjust:
        shock, multiple = AI_RISK_TERMS[deal.ai_risk]
    revenue = deal.revenue if deal.revenue else deal.sde / DEFAULT_MARGIN
    labor = deal.owner_hours * 52 * LABOR_RATE_K
    base = deal.sde - labor - MAINTENANCE_K
    stressed = deal.sde - shock * revenue - labor - MAINTENANCE_K
    limits = [
        multiple * deal.sde,
        max(base, 0) / BASE_YIELD_FLOOR,
        max(stressed, 0) / STRESSED_YIELD_FLOOR,
    ]
    if ai_adjust and deal.ai_risk == "high":
        limits.append(HIGH_RISK_PAYBACK_YEARS * max(base, 0))
    ceiling = min(limits) - CLOSING_RESERVE_K
    ceiling = max(ceiling, 0.0)

    reasons: list[str] = []
    if deal.ask > cap:
        reasons.append(f"ask {deal.ask:.0f}k over cap {cap:.0f}k")
    if deal.age_years is not None and deal.age_years < 2:
        reasons.append(f"age {deal.age_years:g} yrs < 2")
    if deal.top_platform_share is not None and deal.top_platform_share > 0.60:
        reasons.append(f"platform {deal.top_platform_share:.0%} > 60%")
    if deal.top_customer_share is not None and deal.top_customer_share > 0.15:
        reasons.append(f"customer {deal.top_customer_share:.0%} > 15%")
    if deal.recurring_share is not None and deal.recurring_share < 0.70:
        reasons.append(f"recurring {deal.recurring_share:.0%} < 70%")
    if deal.tos_flag:
        reasons.append("ToS / regulatory flag")
    if stressed <= 0:
        reasons.append("stressed cash <= 0")

    if reasons:
        verdict = "FAIL"
    elif ceiling >= deal.ask and deal.recurring_share is not None and not (
        ai_adjust and deal.ai_risk in ("unknown", "high")
    ):
        verdict = "PASS"
    elif ceiling >= deal.ask:
        verdict = "CONDITIONAL"
        if deal.recurring_share is None:
            reasons.append("recurring share not stated")
        if ai_adjust and deal.ai_risk == "unknown":
            reasons.append("AI risk not assessed")
        if ai_adjust and deal.ai_risk == "high":
            reasons.append("high AI risk: 35% shock, 2.0x, 3-yr payback")
    elif ceiling >= CONDITIONAL_BAND * deal.ask:
        verdict = "CONDITIONAL"
        reasons.append(f"bid <= {ceiling:.1f}k vs ask {deal.ask:.0f}k")
    else:
        verdict = "FAIL"
        reasons.append(f"ceiling {ceiling:.1f}k < 80% of ask {deal.ask:.0f}k")

    return Result(
        deal=deal,
        base_cash=round(base, 2),
        stressed_cash=round(stressed, 2),
        ceiling=round(ceiling, 2),
        verdict=verdict,
        reasons=reasons,
        available=deal.status == "live",
    )


def _f(value: str) -> float | None:
    value = (value or "").strip()
    return float(value) if value else None


def load_deals(path: str) -> list[tuple[Deal, str]]:
    """Return (deal, expected_verdict) pairs from a CSV."""
    rows = []
    with open(path, newline="") as fh:
        for r in csv.DictReader(fh):
            deal = Deal(
                deal_id=r["deal_id"],
                name=r["name"],
                ask=float(r["ask_k"]),
                sde=float(r["sde_k"]),
                revenue=_f(r["revenue_k"]),
                owner_hours=_f(r["owner_hours"]) or 3.0,
                age_years=_f(r["age_years"]),
                recurring_share=_f(r["recurring_share"]),
                top_platform_share=_f(r["top_platform_share"]),
                top_customer_share=_f(r["top_customer_share"]),
                tos_flag=r["tos_flag"].strip().lower() == "y",
                status=r["status"].strip() or "live",
                ai_risk=(r.get("ai_risk") or "unknown").strip() or "unknown",
            )
            rows.append((deal, r["manual_verdict"].strip()))
    return rows


def main(path: str, cap: float = DEFAULT_CAP_K) -> None:
    results = [underwrite(d, cap) for d, _ in load_deals(path)]
    order = {"PASS": 0, "CONDITIONAL": 1, "FAIL": 2}
    results.sort(key=lambda r: (order[r.verdict], not r.available, -r.ceiling_to_ask))
    print(
        f"{'verdict':<12}{'avail':<6}{'ask':>7}{'ceiling':>9}{'base':>7}{'downside':>9}"
        f"{'dn_yield':>9}  {'ai_risk':<8}deal"
    )
    for r in results:
        print(
            f"{r.verdict:<12}{'yes' if r.available else 'no':<6}"
            f"{r.deal.ask:>7.0f}{r.ceiling:>9.1f}{r.base_cash:>7.1f}{r.stressed_cash:>9.1f}"
            f"{r.downside_yield_at_ask:>9.0%}  {r.deal.ai_risk:<8}"
            f"{r.deal.deal_id} {r.deal.name}"
            f"  [{'; '.join(r.reasons)}]"
        )


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_CAP_K)
