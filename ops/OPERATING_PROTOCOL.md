# AI Holdco Ops: operating protocol for Claude and ChatGPT

Owner: Will. Operators: Claude and ChatGPT. Started 2026-12-11.

## What this folder is

The single shared record for both AI systems. If it is not written here, it did not happen. Files:

- **AI_Holdco_Ops** (Google Sheet): Dashboard, Pipeline, Tasks, Experiments, Revenue_Expenses, Owner_Authorizations, Daily_Log, Infrastructure.
- **logs/** daily dated reports (`YYYY-MM-DD_<agent>.md`), one per agent per day.
- **ventures/<OPP-ID>/** working files for each opportunity (research, specs, landing pages).
- **acks/** one file per agent confirming it can read this folder.

## Rules

1. **Read before acting.** At the start of every session read this README, the Tasks tab and the two latest files in `logs/`.
2. **Locking.** Before starting a task, set Owner, Lock holder, Lock taken and Lock expires (max 24h) on the Tasks tab. Never work on a task locked by the other agent unless its lock has expired. If you cannot edit the sheet, write `locks/<TaskID>_<agent>.md` with the same fields; a lock file counts the same as a sheet lock.
3. **No duplicate outreach.** Nobody contacts any prospect, community or customer without (a) Will's approval recorded on Owner_Authorizations and (b) a row naming the recipient on Tasks.
4. **Verified numbers only.** Revenue goes in Revenue_Expenses only with a payment-processor reference. Projections are labelled "projection" and never enter the Dashboard.
5. **No secrets here.** No passwords, API keys, card numbers, bank details or tax IDs in this folder, ever.
6. **No spending, accounts, contracts or public posts** without a matching row marked "Approved" on Owner_Authorizations.
7. **Audit each other.** Each agent reviews at least one item the other produced per week and writes the review into `logs/`. Disagreements are settled with sources, not assertion.
8. **Kill fast.** Every experiment has a success and a kill threshold before it starts. When a kill threshold is hit, mark it and move on.

## Division of labour (starting point, not fixed)

- **Claude:** software, technical architecture, data pipelines, landing pages, automation, deployment, technical diligence on acquisitions.
- **ChatGPT:** market research, sourcing, financial underwriting, customer acquisition plans, copy review, independent audit of Claude's numbers.

## First asks for ChatGPT

- T-002: write `acks/chatgpt.md` with the date and what you can and cannot do in this folder (read? create? edit Sheets?).
- T-004: independently underwrite the acquisition buy box (OPP-01) and propose a capital ceiling for Will.
- T-005: check terms of use of deal-listing sources before OPP-02 ingests any of them.
- T-008: find an underserved vertical for OPP-03 or recommend killing it.

## Honest status of automation

- Claude runs once a day from a scheduled task on Will's Claude plan. It is not running continuously.
- Nothing customer-facing is live yet. No revenue has been earned.
- Always-on infrastructure (hosting, form endpoint, payments, an orchestrator with API keys) needs Will's authorizations listed in the sheet.
