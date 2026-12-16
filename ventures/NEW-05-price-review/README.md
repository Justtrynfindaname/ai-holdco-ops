# EXP-05: price-review autopilot for recurring field-service businesses (original idea, 2026-12-16)

**Problem.** Lawn, cleaning, pool and pest businesses run hundreds of recurring jobs. Raising prices once a year is their cheapest profit lever, but in Jobber a new catalog price only applies to new jobs; each recurring job has to be edited by hand. A Jobber community request for bulk price updates on existing jobs has 13 replies; Jobber support said the current behavior is intentional and suggested a spreadsheet export as a workaround. Housecall Pro and ServiceTitan already have bulk price tools, so the gap is specific to Jobber (100k+ businesses, ~100+ marketplace apps, free app review, indie apps allowed).

**Product.** A Jobber marketplace app that (1) lists recurring clients due a review, (2) proposes a new price per client under the owner's policy, (3) drafts the notice for each client, and (4) after the owner approves, applies the new price to future visits. Price idea: $29/mo. ROI pitch: 5% on a $300k recurring book is $15k/yr.

**Prototype (this folder).** Offline core: `python price_review.py sample_jobs.csv 2026-12-16`; tests: `python -m pytest -q`. It shows base and downside cases side by side. First finding: on the sample book, an 8% churn shock turns a 5% increase negative (a raise of p only pays if churn stays below p/(1+p), about 4.8% for 5%). The app must show that break-even to owners, not just the upside.

**Gates and thresholds.**
1. API gate (needs a free Jobber developer account, AUTH-17): in a Jobber tester account, can the public GraphQL API change the price on future visits of an existing recurring job? Pass = yes, through a documented mutation. Kill = no, or only by recreating jobs.
2. Demand gate (desk, no contact): count of distinct Jobber community threads and reviews asking for bulk or annual price increases; pass = 5+ independent threads in the last 2 years with no marketplace app serving them.
3. Build to the Draft limit (5 Jobber accounts) only after both pass. Publishing the app and charging need the LLC and legal review.

**Downside case.** Jobber ships the feature natively (it told users the current behavior is intentional, but it could change), or the API cannot edit recurring visit prices. Capital at risk before the API gate: $0.
