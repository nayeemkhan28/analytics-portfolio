# Data quality and source-to-target reconciliation

Original synthetic batch case study · Python · SQLite · exception management

## Business brief
A fictional reporting analyst must decide whether a daily order extract can be released to reporting. Row counts alone appear healthy: both source and target have 100 rows. This project reconciles keys, duplicates and amounts before allowing the batch to pass.

## Findings
There are **101 distinct keys across both sides**, of which **96 match** (95.05% of union keys). Five keys require review: two missing from target, one target-only, one duplicate key and one amount mismatch. Target minus source totals equal **CAD -38.50**. These planted defects demonstrate control behavior; they are not actual business incidents.

![Reconciliation scorecard](dashboard.svg)

## Recommended action and release gate
Hold this illustrative batch until the five exception keys are resolved or explicitly waived by an accountable data owner. Investigate missing extracts, duplicate ingestion, unexpected target keys and amount transformations separately. Preserve source snapshots and an exception audit trail. A passing row count is insufficient, and even a zero aggregate amount difference can hide offsetting errors. This project produces evidence and exceptions; it does not automatically change production data or deploy a release gate.

## Method and KPI contract
Aggregate each side by order_id before joining the union of keys, so duplicate keys cannot multiply join rows. Primary status precedence: target_only, source_only, duplicate_key, amount_mismatch, matched. Statuses are mutually exclusive; duplicate-key status may mask an amount discrepancy on the same key, so source/target amounts and delta remain visible. Null/invalid keys and null amounts are not generated here; production ingestion must reject or quarantine them before this query. Dates are carried in the raw files but not reconciled; this is a single fixed batch with amount-and-key scope.

Matched rate = matched unique union keys / all unique union keys, not row accuracy or source completeness. Amount delta = target − source, in integer CAD cents. Duplicate row excess in target is 1. Net amount difference is a batch reconciliation signal, not a loss estimate.

## Reproduce and validate
Run `python3 build.py` using Python 3 standard library only. It regenerates source.csv, target.csv, reconcile.sql, exceptions.csv, results.json, dashboard.svg and README. Source keys 1–100 have deterministic amounts; target omits 7 and 42, duplicates 15, adds 101 and adjusts 20 by CAD 5. No external data, personal information or third-party dataset licensing is involved.

The SQL runs in SQLite. Assertions validate exact planted exception keys, 101 union keys, 96 matches, source and target amount conservation after aggregation, delta reconciliation and an offsetting-error fixture. Counts of rows, keys and exceptions are intentionally separate. All checks passed.

## Data dictionary
|Field|Meaning|
|---|---|
|order_id|Synthetic business key; expected unique on each side|
|order_date|ISO batch date, 2025-11-30|
|amount_cents|Original synthetic order amount, CAD cents|
|source_rows / target_rows|Count for each key on each side; zero if absent|
|source_cents / target_cents|Summed amount by key; zero for absent side|
|delta_cents|Target amount minus source amount|
|status|Primary mutually exclusive reconciliation status|

## Power BI guide
No PBIX is included or claimed. Import exceptions.csv for the exception worklist and results.json for batch summary. Keep batch totals separate from exception rows; counting the exception file cannot measure total matched rate. In Power Query, convert results.json status_counts to a two-column status/count table; load the top-level summary as one batch row. Format amount fields as CAD after dividing cents by 100. Cards: source rows, target rows, union keys, matched keys and delta. Bars: status counts; worklist: key, primary status, source/target row counts and amounts. Acceptance: five worklist rows, 96 matched out of 101 union keys, 100 rows each side and the signed delta above. Future multi-batch reports require batch_id on all tables and a one-to-many batch dimension. dashboard.svg is a static analysis visual, not a Power BI export.
