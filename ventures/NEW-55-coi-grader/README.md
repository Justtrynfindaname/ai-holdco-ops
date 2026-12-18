# NEW-55 COI Grader (private MVP, not launched)

T-055, 2026-12-18 14:30Z. Rule changed from "no self-serve tool exists" to
"proven paid rivals + clear wedge + inbound channel usable without Will's name".

## Re-score of killed ideas (top 4 only; rest still fail on channel or policy)
| Idea | Paid rivals proven? | Wedge | Inbound without Will's name | Verdict |
|---|---|---|---|---|
| COI tracking for SMB (T-023) | Yes: MyCOI $1.5-3k/yr, SmartCompliance $2-4k/yr, CertFocus $7.5k min (vertikalrms 2026 pricing guide) | Flat ~$39-79/mo, no annual contract, instant A-F grade + "send this fix to your vendor" email | SEO + free Capterra/GetApp basic listings | **Pick (conditional)** |
| Shopify app (T-024) | Yes, but 22.5k apps, 51% zero reviews, top 1% take ~72% of est. revenue (RevenueHunt Jun 2026) | Needs a niche gate first | App Store search | Second |
| Apify actor (INTEL-01) | Yes but tiny: 13 actors made $20 in 3 days (dev.to, Mar 2026); 19 SAM.gov actors alone | None | Store search | Killed again |
| Jobber price review (EXP-05) | Atesen, WellPriced | Price only | Jobber marketplace | Weak, Jobber absorbing features |

## Why COI
Spend is proven and recurring (property managers, GCs, franchisors must hold vendor
certificates). Incumbents sell annual contracts with minimums; an SMB with 20-150
vendors is overpaying or on spreadsheets. 20 customers x $49/mo = ~$1k MRR milestone.

## Downside case
Free entrants exist (Wardly "free forever" on Capterra, Certcove, COI Pro), so price is
not a moat. SEO inbound may take 6-12 months to produce trials; if 0 trials after 90
days live, kill. AI cloning risk HIGH (parsing is easy to copy). Insurance-adjacent
advice risk: product must say it is not insurance or legal advice (attorney review).

## Kill / success thresholds (after LLC + legal review + launch)
- 90 days: >=10 trial signups and >=2 paying, else kill.
- 180 days: >=$500 MRR, else kill.

## MVP state
`coi_grader.py`: parses certificate text (pdftotext), checks required coverages,
expiry, additional insured, waiver, minimum limits, holder; returns A-F grade + issues.
3 tests pass on a synthetic certificate. Next: LLM fallback for scanned certs,
vendor list + expiry reminder emails, one-page web app.
No accounts, spend, publication or contact.
