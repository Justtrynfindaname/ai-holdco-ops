# OPP-01 underwriter (EXP-04)

One function that applies the agreed buy-box method (T-004, T-026, T-028, T-031) to any listing, so each scan (T-034) judges deals the same way.

    python underwrite.py deals_backtest.csv [cap_k]   # ranked table
    python -m pytest -q test_underwrite.py            # backtest

Ceiling = min(3.5x SDE, base cash / 25%, stressed cash / 15%) - $25k closing and reserve, with labor at $50/h, $4k/yr maintenance and a 20% revenue shock (costs fixed). Hard fails: over cap, age < 2 yrs, platform > 60%, customer > 15%, recurring < 70%, ToS flag. PASS needs a stated recurring share.

Backtest 2026-12-16 on 33 listings the agents screened by hand (T-026, T-031, T-033): reproduces ChatGPT's T-028 figures to the cent, Claude's T-031 figures, and 32 of 33 manual verdicts (97%). The one disagreement: Flippa 12260023 (outsourcing SaaS, 48% margin) was called conditional in T-026, but under the stressed 15% floor added in T-028 its ceiling is about $60k against an $80k ask, so it fails. The engine is stricter than the early manual screen.

## Update 2026-12-16: $300k cap, AI risk as a rated factor

Will raised the cap to $300k (AUTH-16) and asked for AI-disruption risk to be weighed without excluding AI-exposed or AI-enabled businesses. Every deal is screened on the normal method. It is also rated `ai_risk` low / medium / high / unknown (`ai_risk_from_answers()` scores five questions), and the output shows an AI-downside ceiling (a 35% revenue shock) next to the normal ceiling. The rating informs the write-up and the bid. It does not change the verdict.

Re-run of the 33 listings at $300k: no live PASS. Three live CONDITIONALs:
- Quiet Light 18789473 flyer templates: $120k ask, ceiling $154k, AI-downside ceiling $94k, high AI risk; recurring share not stated.
- Acquire ox7klkm0w4 proofreading SaaS: $150k ask, bid at most $124k, AI-downside ceiling $73k, high AI risk.
- Flippa 13555723 WP form-to-CRM plugin: $80k ask, bid at most $70k, AI-downside ceiling $46k, medium AI risk.
Listing data is from 2026-12-15; availability must be rechecked.

Every deal output shows the base case and the downside case side by side (downside cash and downside yield at the asking price), as Will asked on 2026-12-16. If a deal is financed with debt, the downside case must also cover debt service; that check gets added when a loan structure is proposed.

All inputs are seller-stated. Nothing here is verified financial data.

## Levered screen (`levered.py`, T-078)

For deals priced above Will's $300k cash limit. Shows cash in (10% equity plus six
months of debt service held back), cash after debt in a base and a -20% revenue
case, and the highest price that keeps cash in <= $300k, lender coverage >= 1.25x
and downside coverage >= 1.10x. Manager, rent and decremental-margin inputs are
assumptions until a seller answers; edit `DEALS` when they do.

Run `python levered.py`.

T-080 (2026-12-22) correction to the T-079 "price must be about 2x SDE or less"
rule: that holds only for thin-margin businesses. The limit depends on margin. With no manager
cost, the highest passing multiple is about 1.1-2.9x at a 20% SDE margin and about
4.0-4.7x at 50% (before the $300k cash limit, which binds near a $1.6M price).
Screen for SDE margin >= 40% first. Dated listing sources that load without an
account: dealledger.org (by type), joinaccredited.com/deals, rejigg.com/for-sale.

T-082 (2026-12-22): 11 deals added to `levered.py`/`deals_backtest.csv`. On rejigg.com, detail pages with no
asking price can be read by WebFetch as if revenue were the price and SDE were revenue. Use
the figures on the category or state page.

T-083 (2026-12-22): `decline_path()` shows cash after debt each year if revenue shrinks
steadily and is not replaced. Run it on every financed lead: a deal can pass the one-off
-20% case and still lose money by year 4 (Texas medical supply at -8% a year). A seller's
"95% retention" claim means about -5% a year before new sales.

T-086 (2026-12-23): before modeling any lead, search its description for other listings of
the same business. The guitar-string jewelry store was on Flippa twice: $310K ask on $12.9K a
month, and an ended broker listing at $780K (cut from $1.05M) on $8.3K a month. Model both
profit figures until the seller explains the gap.
