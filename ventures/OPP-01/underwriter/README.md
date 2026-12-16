# OPP-01 underwriter (EXP-04)

One function that applies the agreed buy-box method (T-004, T-026, T-028, T-031) to any listing, so each scan (T-034) judges deals the same way.

    python underwrite.py deals_backtest.csv [cap_k]   # ranked table
    python -m pytest -q test_underwrite.py            # backtest

Ceiling = min(3.5x SDE, base cash / 25%, stressed cash / 15%) - $25k closing and reserve, with labor at $50/h, $4k/yr maintenance and a 20% revenue shock (costs fixed). Hard fails: over cap, age < 2 yrs, platform > 60%, customer > 15%, recurring < 70%, ToS flag. PASS needs a stated recurring share.

Backtest 2026-12-16 on 33 listings the agents screened by hand (T-026, T-031, T-033): reproduces ChatGPT's T-028 figures to the cent, Claude's T-031 figures, and 32 of 33 manual verdicts (97%). The one disagreement: Flippa 12260023 (outsourcing SaaS, 48% margin) was called conditional in T-026, but under the stressed 15% floor added in T-028 its ceiling is about $60k against an $80k ask, so it fails. The engine is stricter than the early manual screen.

## Update 2026-12-16: AUTH-16 cap $300k and AI-disruption risk

Will raised the cap to $300k (quality over quantity) and asked for AI-disruption risk to be weighed in every screen. Each deal now carries `ai_risk`:

| ai_risk | Revenue shock | SDE multiple cap | Effect |
|---|---|---|---|
| low (system of record, payments, compliance, proprietary data, physical or regulated workflow) | 20% | 3.5x | standard |
| medium (a feature AI agents or platforms could absorb) | 35% | 3.0x | lower ceiling |
| unknown | 35% | 3.0x | cannot PASS until assessed |
| high (a general model already does the core job: content, templates, proofreading, text-to-SQL, thin AI wrappers) | 35% | 2.0x + 3-yr payback | priced in, CONDITIONAL at best (not excluded: disruption takes time) |

`ai_risk_from_answers()` scores five questions into a level. The backtest of the old manual verdicts runs with `cap=125, ai_adjust=False`.

Re-ranked on the new terms, none of the 33 listings is a live PASS or CONDITIONAL. The two former live conditionals fail: the WP form-to-CRM plugin drops to a $45.7k ceiling (medium risk), and the flyer templates are high risk. (Later the same day Will said AI-exposed and AI-enabled businesses stay in scope because disruption takes time, so high risk is now priced in rather than excluded.) With a $300k cap, the target shifts toward low-AI-risk businesses: systems of record, payments, compliance, and AI-improvable service businesses.

Every deal output shows the base case and the downside case side by side (downside cash and downside yield at the asking price), as Will asked on 2026-12-16. If a deal is financed with debt, the downside case must also cover debt service; that check gets added when a loan structure is proposed.

All inputs are seller-stated. Nothing here is verified financial data.
