# Service operations: business requirements and KPI reporting

Original synthetic business analyst case study with a traceable reporting specification and executable SQL.

## Business problem
A fictional support manager needs a consistent weekly service report. Teams currently mix resolved-ticket SLA compliance with open backlog, hiding overdue work. This project defines the reporting contract, builds an illustrative scorecard, and supplies acceptance tests.

## Findings
The October intake contains 120 tickets: 101 resolved and 19 open at 2025-11-01 00:00 UTC. 23/101 resolved tickets met SLA (22.77%); 19 open tickets were overdue. These are generated scenario results, not actual service performance.

![Service scorecard](dashboard.svg)

## Recommended action
Triage open overdue tickets by age and team before celebrating resolved-ticket compliance. Review queue capacity and handoffs, then pilot a daily aging review. No causal improvement or staffing requirement can be inferred without workload, effort and customer-impact data. Team comparisons also reflect different fictional targets and generated case mix.

## Reproduction and validation
Run `python3 build.py` with Python 3 standard library only. Seed 2830 regenerates tickets.csv, analysis.sql, results.json, dashboard.svg and README.md. The SQL runs in in-memory SQLite. Assertions reconcile team totals, resolved plus open, and independent Python SLA and overdue calculations. Dates use UTC; elapsed calendar hours, not business hours. Six-decimal rounding stabilizes SQLite floating-point boundary comparisons. No external dataset, personal data or reuse restrictions apply to the original synthetic records.

## Data dictionary
|Field|Definition|
|---|---|
|ticket_id|Unique integer case key|
|team|Billing, Technical or Accounts|
|created_at|ISO UTC timestamp without suffix, October 2025|
|resolved_at|ISO UTC resolution timestamp before cutoff; empty means open as of cutoff|
|sla_hours|Fictional target: Technical 48, other teams 24 calendar hours|

One row per ticket; no reopen, pause, transfer or deletion history. This is an October-created cohort, not a complete all-history backlog. Results cannot be extrapolated to tickets created before October.

## Deliverables
- [Requirements, KPI contract and traceability](requirements.md)
- [SQL](analysis.sql), [saved results](results.json), [full synthetic data](tickets.csv)
- [Power BI implementation guide](power-bi.md); no PBIX is included or claimed
- [LinkedIn draft](linkedin-draft.md), prepared for review and not published
