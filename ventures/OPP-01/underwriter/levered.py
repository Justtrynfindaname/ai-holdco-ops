"""Levered screen for SBA-size deals (T-078). All figures USD thousands, pre-tax.

Will's limit is $300k of his own cash in, not price (AUTH-22). This adds the
debt side that underwrite.py lacks: total project cost, equity, reserve held
back, and cash after debt service in a base and a -20% revenue case.

Rules used (checked 2026-12-22):
  - SBA initial acquisition: 10% equity of total project cost, DSCR >= 1.25x
    on last fiscal year, no projections (SOP 50 10 8.1).
  - Rate: 10.25% = prime 7.25% + 3.0%, the 7(a) variable cap over $350k.
  - FY2027 guaranty fee on the 75% guaranteed share: 3% to $700k loan,
    else 3.5% to $1M guaranteed and 3.75% above.
Assumptions, not facts: $40k closing/diligence, reserve = 6 months of debt
service in cash, manager/rent adjustments and decremental margins per deal.
"""

from dataclasses import dataclass

RATE, YEARS, EQUITY, CLOSING_K, SHOCK = 0.1025, 10, 0.10, 40.0, 0.20
CASH_LIMIT_K, MIN_DSCR, MIN_DOWNSIDE_DSCR = 300.0, 1.25, 1.10


@dataclass
class LeveredDeal:
    name: str
    price: float
    earnings: float  # seller-stated SDE/EBITDA
    revenue: float
    adjustments: float  # manager, rent etc. the stated figure may leave out
    decremental_margin: float  # profit lost per $1 of revenue lost
    working_capital: float = 50.0


def guaranty_fee(loan: float) -> float:
    guaranteed = 0.75 * loan
    if loan <= 700:
        return 0.03 * guaranteed
    return 0.035 * min(guaranteed, 1000) + 0.0375 * max(guaranteed - 1000, 0)


def annual_debt_service(loan: float) -> float:
    r = RATE / 12
    return 12 * loan * r / (1 - (1 + r) ** (-12 * YEARS))


def run(d: LeveredDeal, price: float | None = None) -> dict:
    price = d.price if price is None else price
    loan = 0.0
    for _ in range(50):  # the fee is itself financed
        project = price + CLOSING_K + d.working_capital + guaranty_fee(loan)
        loan = (1 - EQUITY) * project
    service = annual_debt_service(loan)
    base = d.earnings - d.adjustments
    down = base - SHOCK * d.revenue * d.decremental_margin
    cash_in = EQUITY * project + service / 2
    return dict(price=price, loan=loan, service=service, cash_in=cash_in,
                base=base - service, down=down - service,
                dscr=base / service, down_dscr=down / service,
                ok=cash_in <= CASH_LIMIT_K and base / service >= MIN_DSCR
                and down / service >= MIN_DOWNSIDE_DSCR)


def max_price(d: LeveredDeal) -> float:
    """Highest price meeting the cash limit and both coverage floors."""
    lo, hi = 0.0, 5000.0
    if not run(d, 1.0)["ok"]:
        return 0.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if run(d, mid)["ok"] else (lo, mid)
    return lo


def decline_path(d: LeveredDeal, rate: float, price: float | None = None, years: int = YEARS) -> list[float]:
    """Cash after debt per year if revenue shrinks by `rate` a year with no new sales.

    The one-off -20% case misses slow erosion, which debt service does not follow
    down (T-083). Costs other than the decremental margin are held fixed.
    """
    base = run(d, price)["base"]
    return [base - d.revenue * d.decremental_margin * (1 - (1 - rate) ** y) for y in range(1, years + 1)]


DEALS = [
    LeveredDeal("Phone validation SDH-1216-2 (no ask; 3.5x)", 1583, 452.3, 565.4, 40, 0.85),
    LeveredDeal("Auto transport broker SDH-1215-1", 1500, 427, 2670, 60, 0.25, 125),
    LeveredDeal("Lighting SDH-1217-1", 1310, 424.7, 1771.6, 60, 0.52, 100),
    LeveredDeal("Testing lab: figures as stated", 1600, 441, 673, 0, 0.888),
    LeveredDeal("Testing lab: + $90k manager", 1600, 441, 673, 90, 0.888),
    LeveredDeal("Testing lab: + manager + $88k rent", 1600, 441, 673, 178, 0.888),
    # T-080, 2026-12-22. Hired-operator costs and decremental margins are assumptions.
    LeveredDeal("Accreditation SaaS VA (Rejigg 111685): stated", 1000, 517, 928, 0, 0.85),
    LeveredDeal("Accreditation SaaS: + $120k operator", 1000, 517, 928, 120, 0.85),
    LeveredDeal("Accreditation SaaS: + $180k operator/dev", 1000, 517, 928, 180, 0.85),
    LeveredDeal("Research cloud FL (BBF-556-500130): stated", 1395, 500.5, 728.8, 0, 0.80),
    LeveredDeal("Research cloud FL: + $130k sysadmin", 1395, 500.5, 728.8, 130, 0.80),
    LeveredDeal("Research cloud: + sysadmin + $60k servers", 1395, 500.5, 728.8, 190, 0.80),
    LeveredDeal("Water treatment route FL (3949268)", 1200, 299.4, 957.9, 0, 0.50),
    LeveredDeal("Union fire protection IL (tworld)", 2000, 650.9, 6000, 120, 0.25),
    # T-081, 2026-12-22. Operator costs and decremental margins are assumptions.
    LeveredDeal("CRE marketing software CA (Rejigg 109061)", 600, 245, 565, 0, 0.80),
    LeveredDeal("CRE marketing software: + $60k part-time op", 600, 245, 565, 60, 0.80),
    LeveredDeal("CRE marketing software: + $100k operator", 600, 245, 565, 100, 0.80),
    LeveredDeal("Back-office software ME (Rejigg 113461)", 495, 165, 520, 0, 0.60),
    LeveredDeal("Chronic care software IL (Rejigg 123137)", 750, 170, 360, 0, 0.80),
    LeveredDeal("Cloud communications NY (Rejigg 123914)", 1300, 195, 275, 0, 0.70),
    LeveredDeal("Subscription marketing software: + $100k op", 1250, 325, 650, 100, 0.80),
    LeveredDeal("Petroleum compliance software PA (4.1x)", 2400, 588, 1800, 0, 0.70),
    LeveredDeal("Data licensing AL (3.4x): + $100k operator", 2000, 588, 1100, 100, 0.85),
    # T-082, 2026-12-22. $150k working capital for the distributor (receivables and stock) is an assumption.
    LeveredDeal("Medical supply TX (BBN 1022211): stated", 1700, 566.2, 2350.8, 0, 0.35, 150),
    LeveredDeal("Medical supply TX: + $90k manager", 1700, 566.2, 2350.8, 90, 0.35, 150),
    LeveredDeal("Medical supply TX: + $130k manager", 1700, 566.2, 2350.8, 130, 0.35, 150),
    LeveredDeal("Compliance consulting/software PA: stated", 800, 230, 570, 0, 0.70),
    LeveredDeal("Compliance consulting PA: + $90k operator", 800, 230, 570, 90, 0.70),
    LeveredDeal("HVAC IN (SDH 12/22): + $90k manager", 1600, 443.7, 1244.2, 90, 0.50),
    LeveredDeal("Adventure park IL (SDH 12/22): stated", 2200, 432.2, 2127.6, 0, 0.70),
    LeveredDeal("Smog station CA (SDH 12/22): + $90k manager", 3800, 1025.1, 2065.6, 90, 0.70),
    LeveredDeal("Car wash GA (SDH 12/22): stated, 10-yr loan", 6400, 752, 1246, 0, 0.80),
    LeveredDeal("Mortgage software IL (Rejigg 112758): stated", 1000, 170, 675, 0, 0.70),
    LeveredDeal("Web support agency IL (Rejigg 123368): stated", 750, 175, 795, 0, 0.50),
    # T-088, 2026-12-24, BusinessBroker.net daily feed. Operator costs, decremental margins and working capital are assumptions.
    LeveredDeal("Masonry AZ (BBN 1020419): + $150k GM/estimator", 1300, 978, 2760, 150, 0.40, 150),
    LeveredDeal("Masonry AZ: 2026 volume 35% lower", 1300, 978 - 0.35 * 2760 * 0.40, 2760 * 0.65, 150, 0.40, 150),
    LeveredDeal("Masonry AZ: 2026 volume 50% lower", 1300, 978 - 0.50 * 2760 * 0.40, 2760 * 0.50, 150, 0.40, 150),
    LeveredDeal("Security installer TX (BBN 1022371): + $110k op", 750, 462.3, 811.8, 110, 0.70),
    LeveredDeal("Security installer TX: earlier $397k + $110k op", 750, 396.9, 780.2, 110, 0.70),
    LeveredDeal("Lab equipment repair LA (BBN 1022159): + $80k op", 825, 255.8, 772.5, 80, 0.60),
    LeveredDeal("Automation controls MA (BBN 1021991): + $120k op", 995, 432.3, 1138.7, 120, 0.50, 100),
    LeveredDeal("Auto repair Cape Coral FL (1022319): + $90k mgr", 2195, 664.4, 4196.9, 90, 0.40, 75),
    LeveredDeal("Towing Phoenix (1020575): + $80k manager", 1500, 440, 2347, 80, 0.50, 75),
    LeveredDeal("Landscape/snow NH (1021494): + $100k manager", 1475, 491.9, 1418.4, 100, 0.45, 75),
    LeveredDeal("HVAC NH (1017722): + $90k manager", 750, 303.9, 1011, 90, 0.45),
    LeveredDeal("Auto repair Pittsburgh (1021940): + $85k mgr", 1500, 441.2, 1515.5, 85, 0.50),
    # T-090, 2026-12-25. Two retiring owners replaced at the Boston median ($106k each + 15%), an assumption.
    LeveredDeal("Boston condo manager (BBS 2567151): + $244k staff", 1750, 700, 2200, 244, 0.50, 75),
    LeveredDeal("Boston condo manager: 0.70 lost per $1", 1750, 700, 2200, 244, 0.70, 75),
    LeveredDeal("Boston condo manager: at $1.5M", 1500, 700, 2200, 244, 0.50, 75),
    # T-094, 2026-12-26, Viking Mergers. No ask on the pest line (3.0x assumed); manager costs are assumptions.
    LeveredDeal("Pest monitoring line (Viking 2090): stated, 3.0x", 1192, 397.3, 743.9, 0, 0.66, 75),
    LeveredDeal("Pest monitoring line: + $60k part-time op", 1192, 397.3, 743.9, 60, 0.66, 75),
    LeveredDeal("Pest monitoring line: + $110k manager", 1192, 397.3, 743.9, 110, 0.66, 75),
    LeveredDeal("Component assembler (Viking 2072): + $110k mgr", 1675, 597.3, 1503.3, 110, 0.42, 125),
    LeveredDeal("Component assembler: + $150k manager", 1675, 597.3, 1503.3, 150, 0.42, 125),
    LeveredDeal("Online auctions VA (Viking 2029): + $110k mgr", 1250, 412.7, 678.2, 110, 0.75),
    LeveredDeal("Promo importer (Viking 2040): 3.0x + $130k mgr", 3600, 1200, 4800, 130, 0.35, 200),
]

if __name__ == "__main__":
    print(f"{'deal':<46}{'price':>6}{'cash_in':>8}{'loan':>6}{'debt/y':>7}{'base':>6}{'down':>6}{'dscr':>6}{'dn':>6}{'maxbid':>7}")
    for d in DEALS:
        r = run(d)
        print(f"{d.name:<46}{r['price']:>6.0f}{r['cash_in']:>8.0f}{r['loan']:>6.0f}{r['service']:>7.0f}"
              f"{r['base']:>6.0f}{r['down']:>6.0f}{r['dscr']:>6.2f}{r['down_dscr']:>6.2f}{max_price(d):>7.0f}")
