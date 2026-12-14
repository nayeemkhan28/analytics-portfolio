# Workforce capacity and planned utilization

Original synthetic team-level planning case study · Python · SQLite · Power BI guide

## Business brief
A fictional delivery manager needs to identify where planned workload exceeds available hours. The report distinguishes unused capacity from uncovered demand without assuming that time can transfer freely between teams or weeks.

## Findings
Across 24 team-week records, available capacity is **7,176 hours**, demand is **6,705 hours**, assigned work is **6,598 hours**, and uncovered demand is **107 hours**. Weighted planned utilization is **91.95%**, with 578 unused hours across other team-weeks.

|Team|Available h|Demand h|Assigned h|Uncovered h|Utilization %|Unused h|
|---|---:|---:|---:|---:|---:|---:|
|Analytics|1744|1452|1450|2|83.14|294|
|Delivery|3056|2864|2836|28|92.80|220|
|Support|2376|2389|2312|77|97.31|64|

![Capacity scorecard](dashboard.svg)

## Recommendations and limits
Review Support team-week shortages first, validating effort estimates, skill requirements and due dates. Explore rescheduling or cross-training only after confirming work can move. Overall spare hours do not prove sufficient capacity for every workload. These are programmed scenario differences, not actual staffing evidence. The project does not establish a utilization target, individual performance ranking, optimal headcount or hiring recommendation. Demand uncertainty, skills, overtime, quality, meetings and operational buffers are not modeled.

## KPI contract
Available = scheduled hours − leave. Scheduled = modeled FTE × 40 hours per week; 40 is a scenario assumption, not a legal or contractual standard. Assigned = MIN(demand, available) per team-week. Uncovered = MAX(0, demand − available) per team-week, then SUM; never net against spare capacity elsewhere. Unused = available − assigned. Planned utilization = SUM(assigned)/SUM(available); zero denominator returns blank. This is planned allocated time, not observed productive or billable utilization. Available hours include no separate meeting/training allowance.

## Reproduce and validate
Run `python3 build.py` with Python 3 standard library only. Seed 286 regenerates full capacity.csv, analysis.sql, results.json, dashboard.svg and README. Eight Monday-start weeks, September 1–October 20, 2025; three fictional teams. SQL executes against in-memory SQLite. Assertions verify 24 unique team-week keys, nonnegative hours, row reconciliations, weighted aggregates, zero denominator behavior and a fixture showing that shortages cannot be canceled by another team's spare capacity. All records are original synthetic data without employee details or external licensing dependencies.

## Data dictionary
|Field|Meaning|
|---|---|
|week_start|ISO Monday date, unique with team|
|team|Analytics, Delivery or Support, fictional aggregate|
|fte|Modeled full-time-equivalent staffing for the week|
|scheduled_hours|FTE multiplied by scenario 40-hour week|
|leave_hours|Planned absence, sampled 8/16/24/32 hours|
|available_hours|Scheduled less leave|
|demand_hours|Estimated task effort for that team-week|
|assigned_hours|Demand allocated within available capacity|
|uncovered_hours|Positive demand remaining after allocation|

## Power BI guide
No PBIX is included or claimed. Import capacity.csv, type week_start as Date and team as Text; remaining columns Whole number. Relate a week dimension one-to-many to week_start. Measures:

```dax
Available Hours = SUM(capacity[available_hours])
Demand Hours = SUM(capacity[demand_hours])
Assigned Hours = SUM(capacity[assigned_hours])
Uncovered Hours = SUMX(capacity, MAX(0, capacity[demand_hours] - capacity[available_hours]))
Unused Hours = [Available Hours] - [Assigned Hours]
Planned Utilization = DIVIDE([Assigned Hours], [Available Hours])
```

Cards: available, demand, uncovered and utilization. Matrix: week_start × team with uncovered hours; bars: team utilization. Use team/week slicers. Acceptance: all totals and team rows match results.json; shortages remain positive despite spare hours elsewhere; empty denominators return blank; totals use weighted utilization. Explain that skill constraints and actual productivity are absent. dashboard.svg is a static analysis visual, not a Power BI export.
