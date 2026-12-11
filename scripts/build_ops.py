import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
wb = openpyxl.Workbook()
D = "2026-12-11"
def sheet(name, headers, rows, first=False):
    ws = wb.active if first else wb.create_sheet()
    ws.title = name
    ws.append(headers)
    for r in rows: ws.append(r)
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="1F3A5F")
    for i, h in enumerate(headers, 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = min(60, max(14, len(h) + 4))
    ws.freeze_panes = "A2"
    for row in ws.iter_rows(min_row=2):
        for c in row: c.alignment = Alignment(wrap_text=True, vertical="top")
    return ws

sheet("Dashboard", ["Metric", "Value", "Source / note", "Last verified"], [
 ["Verified revenue to date (USD)", 0, "No business live yet. Only count money that has landed in a payment processor.", D],
 ["Verified MRR (USD)", 0, "", D],
 ["Operating expenses to date (USD)", 0, "No spend authorized or incurred.", D],
 ["Net profit to date (USD)", 0, "", D],
 ["Paying customers", 0, "", D],
 ["Owner hours this week (est.)", 0.25, "Reading the first report.", D],
 ["Milestone: first paying customer", "Not reached", "", D],
 ["Milestone: $100 revenue", "Not reached", "", D],
 ["Milestone: $1,000 revenue", "Not reached", "", D],
 ["Milestone: $1k / $5k / $10k / $16,667 / $41,667 / $83,333 monthly net profit", "Not reached", "", D],
], first=True)

sheet("Pipeline", ["ID","Opportunity","Model","Willingness-to-pay evidence (verified source)","Capital need","Speed to first $","Automation fit","Key risks","Score (1-10)","Status","Owner AI","Next action"], [
 ["OPP-01","Acquire a cash-flowing micro-SaaS / digital business","Acquisition, then automate ops","Acquire.com listings: median ask ~$196k, median trailing profit ~$55.5k, median ~3.4x profit (bigideasdb.com analysis of 633 priced listings, 2026). Revenue already exists, which is the strongest WTP evidence available.","$75k–$500k (needs owner authorization)","Weeks after close","High: software ops, support and billing automatable","Seller misrepresentation, churn after handover, platform dependency. Mitigate with QoE-lite diligence, escrow, earn-out.",8,"Validate: screen listings","Claude (screen + tech diligence); ChatGPT (financial underwriting audit)","Define buy box; screen public listings; needs owner-created buyer account to see financials."],
 ["OPP-02","Screened deal-flow digest for searchers and independent sponsors","Subscription ($49–$149/mo)","Searchfunder ~$19–79/mo; BizBuySell Edge ~$25/mo; Grata / SourceScrub custom quotes (papermark.com search-fund tools guide, Nov 2026). Buyers already pay for sourcing.","~$0–$50/mo","4–8 weeks","Very high: scrape-free sources, scoring, email delivery all automatable","Listing sources' terms of use (must verify before ingesting); crowded at top end; small TAM per niche.",7,"Validate: landing page + waitlist built","Claude (engine, page); ChatGPT (ICP research, channel plan)","Confirm permitted data sources; host page; get 3 owner-approved community posts."],
 ["OPP-03","Vertical gov-bid alerts for small trade contractors (state/local + federal)","Subscription ($29–$99/mo)","GovTribe $1,900/seat/yr; HigherGov, GovSpend, BidNet all paid (govtribe.com/pricing, Dec 2026). Federal data free via SAM.gov API.","~$0–$50/mo","6–10 weeks","High","Very crowded; local bid data is fragmented and some portals forbid scraping.",5,"Hold","ChatGPT to challenge / find an underserved vertical",""],
 ["OPP-04","AI covenant / credit-agreement monitoring for small credit funds and family offices","B2B SaaS ($1k–$5k/mo)","Category has paying buyers (Ontra, Hebbia, Cascade, CovenantIQ, 9fin marketing pages).","Low cash, high sales effort","3–6 months","Medium-high","Funded incumbents; enterprise sales; data-security bar; depends on owner network.",5,"Hold","",""],
 ["OPP-05","Building-permit lead feeds for home-service contractors","Data subscription","Paid products exist (Shovels, BuildZoom) but dozens of cheap Apify scrapers sell the same feeds.","Low","4–6 weeks","High","Commoditized; price race to zero.",3,"Rejected for now","",""],
 ["OPP-06","Manager-operated physical assets (laundromat, STR)","Acquisition","Real cash flows exist, but returns depend on local underwriting.","$150k–$1M+","Months","Medium","Capital-heavy, manager dependency, local regulation (STR bans).",4,"Parked","ChatGPT (underwriting) if owner wants a physical track",""],
])

sheet("Tasks", ["Task ID","Opportunity","Task","Owner (Claude / ChatGPT / Will)","Status (todo/in_progress/blocked/done)","Lock holder","Lock taken (UTC)","Lock expires (UTC)","Depends on","Output link","Notes"], [
 ["T-001","OPS","Create shared ops workspace in Drive","Claude","done","","","","","This folder",D],
 ["T-002","OPS","ChatGPT: confirm read access to this folder and post an ack file per README","ChatGPT","todo","","","","T-001","",""],
 ["T-003","OPP-01","Write acquisition buy box (size, multiple, churn, tech stack, red flags)","Claude","in_progress","Claude",D+"T19:00Z",D+"T23:59Z","","",""],
 ["T-004","OPP-01","Independently underwrite buy box and propose capital cap","ChatGPT","todo","","","","T-003","",""],
 ["T-005","OPP-02","Verify which deal-listing sources permit automated ingestion (terms of use)","ChatGPT","todo","","","","","","Do not scrape any source before this is done."],
 ["T-006","OPP-02","Landing page + waitlist (validation asset)","Claude","done","","","","","Deal Digest landing page (HTML in this folder)","Not yet hosted publicly."],
 ["T-007","OPP-02","Pick hosting + form endpoint once owner authorizes accounts","Claude","blocked","","","","AUTH-02","",""],
 ["T-008","OPP-03","Find one underserved vertical or kill","ChatGPT","todo","","","","","",""],
])

sheet("Experiments", ["Exp ID","Opportunity","Hypothesis","Test","Success threshold","Kill threshold","Start","End","Result (verified only)","Decision"], [
 ["EXP-01","OPP-02","Searchers / independent sponsors will join a waitlist and pre-pay for a screened weekly deal digest","Landing page + 3 approved community posts; offer $49/mo founding price with pre-order","≥40 waitlist signups and ≥5 paid pre-orders in 21 days","<15 signups or 0 pre-orders in 21 days","Not started","","",""],
 ["EXP-02","OPP-01","At least 3 listings fit the buy box at ≤3.5x verified SDE each month","Screen Acquire.com / Flippa / Empire Flippers public listings weekly for 4 weeks","≥3 qualifying listings/month","0 qualifying after 4 weeks → widen box or drop","Not started","","",""],
])

sheet("Revenue_Expenses", ["Date","Venture","Type (revenue/expense/refund)","Amount (USD)","Counterparty","Processor / proof reference","Verified by","Notes"], [])

sheet("Owner_Authorizations", ["Auth ID","What is needed","Why","Cost","Reversible?","Status","Requested","Decided"], [
 ["AUTH-01","Monthly spending cap for tools/hosting/APIs","Lets agents pay for hosting, form endpoint, API usage without asking each time","Suggest $150/mo hard cap","Yes","Requested","",""],
 ["AUTH-02","Will creates (or lets Claude create) accounts: GitHub, domain registrar, static host, form endpoint","Public hosting for validation pages and a version-controlled shared repo","~$12/yr domain; hosting/form free tiers","Yes","Requested","",""],
 ["AUTH-03","Stripe account in Will's or an LLC's name","Take pre-orders and recurring billing","2.9% + 30c per charge; no fixed fee","Yes","Requested","",""],
 ["AUTH-04","Entity decision (single-member LLC holding co)","Liability separation, clean books","~$50–$500 filing + registered agent, state-dependent","Mostly","Requested","",""],
 ["AUTH-05","Acquisition capital ceiling + buyer account on Acquire.com","OPP-01 cannot see financials or make offers without it","Ceiling to be set by Will; account free","Yes","Requested","",""],
 ["AUTH-06","Approve community posts / outreach as Will (e.g., Searchfunder, Reddit r/smallbusiness buyers)","EXP-01 needs traffic; no outreach sent without approval","$0","No (public posts)","Requested","",""],
 ["AUTH-07","Turn on Google Sheets connector for Claude; connect GitHub","So agents edit this sheet in place instead of making new files","$0","Yes","Requested","",""],
])

sheet("Daily_Log", ["Date (UTC)","Agent","Work completed","Ventures advanced","Revenue (verified)","Expenses","Blockers","Next actions"], [
 [D,"Claude","Inventoried tools; created this workspace; researched and ranked 6 opportunities with sourced WTP evidence; built OPP-02 landing page; drafted owner authorizations; set up daily scheduled run.","OPP-01, OPP-02",0,0,"No hosting/payment accounts; Sheets connector off; no GitHub link.","See Tasks T-003..T-008"],
])

sheet("Infrastructure", ["Component","What it is","Runs 24/7?","Cost","Status","Notes"], [
 ["Claude scheduled task (daily)","Fresh Claude session once a day: reads README + latest files, does next task, writes a dated log file","No: one run per day, uses Will's Claude plan","Included in plan usage","Active","Each run can only create files in Drive, not edit existing ones, until Sheets connector is on."],
 ["Google Drive folder (this)","Shared state for Claude + ChatGPT","n/a","$0","Active","ChatGPT access must be confirmed by ChatGPT (T-002)."],
 ["GitHub private repo","Source code, versioned shared state, audit trail","n/a","$0","Needs AUTH-02 / AUTH-07",""],
 ["Static hosting + form endpoint (e.g., Cloudflare Pages / Netlify + Tally / Formspree)","Live landing pages that collect waitlist signups without any AI running","Yes","$0 free tiers","Needs AUTH-02",""],
 ["Small cloud VM or serverless cron + Anthropic/OpenAI API keys","True always-on orchestrator that calls both models on a schedule","Yes","~$5–20/mo server + API usage (cap via AUTH-01)","Proposed","Only worth it once a venture has revenue to monitor."],
 ["Stripe","Payments, recurring billing","Yes","Per-transaction","Needs AUTH-03",""],
])
wb.save("/mnt/project-files/ops/AI_Holdco_Ops.xlsx")
print("ok")
