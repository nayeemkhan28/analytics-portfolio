# Reporting requirements and acceptance contract

## Scope and stakeholders
Fictional scenario; requirements are analyst assumptions, not actual stakeholder approvals. Sponsor: support operations manager. Users: team leads and reporting analyst. Data owner: support system administrator. Goal: reconcile October intake and identify SLA misses and overdue work at a fixed snapshot. Out of scope: customer satisfaction, staffing optimization, contractual SLA reporting, forecasting and all-history backlog.

## Process
Current assumed process: export cases → manually count statuses → circulate inconsistent metrics. Proposed process: validated snapshot → governed KPI definitions → team scorecard → overdue triage → owner records corrective action. Refresh proposed daily at 08:00 UTC; the supplied case study is a static snapshot and has no scheduled data refresh.

## Traceability and UAT
|ID|Priority|Requirement and business rule|Implementation|Acceptance example|
|---|---|---|---|---|
|R01|Must|Count unique October-created tickets before cutoff|SQL created; unique-key assertion|Team created counts sum to 120|
|R02|Must|Resolved SLA = resolved within target / resolved; empty denominator returns blank|SQL resolved_within_sla and resolved; Power BI guide|24-hour target and exactly 24 elapsed hours passes; 24h1s fails|
|R03|Must|Open = no resolution at cutoff; overdue if age strictly greater than target|SQL open/open_overdue; independent Python check|Exactly 24h age is not overdue for 24h target; 24h1s is|
|R04|Must|Show open backlog separately from resolved compliance|Dashboard cards and subtitle|101 resolved + 19 open = 120; 19 open overdue|
|R05|Must|Team filtering preserves weighted totals|SQL grouped counts; DAX ratios of sums|Total compliance = 23/101, not average of team percentages|
|R06|Should|Display snapshot timestamp, population and target basis|README and dashboard footnotes|October-created cohort, fixed UTC cutoff and calendar-hour basis visible|
|R07|Must|Reject duplicate keys, negative durations and invalid targets on live ingestion|Production acceptance specification|Duplicate key, resolution before creation or target <=0 prevents refresh; not a deployed ingestion service|

UAT status: supplied synthetic calculations reconciled; business sign-off pending because stakeholders are fictional. Exact-boundary fixtures are executed by validate.py. No production access or security configuration is implemented.

## Assumptions and risks
Resolved timestamps are final; cases cannot reopen. No paused SLA time. Team and target never change. A production event model is required for transfers or reopened cases. Source cutoff must be enforced before calculating snapshot statuses. Production consumers need a full historical population to report total backlog, access based on organizational role, a refresh-failure indicator and documented retention rules. Those are implementation requirements, not delivered integrations.
