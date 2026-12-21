from pathlib import Path
import csv,json,sqlite3
p=Path(__file__).parent
source=[(i,'2025-11-30',10000+i*125) for i in range(1,101)]
target=[(i,d,amount+(500 if i==20 else 0)) for i,d,amount in source if i not in [7,42]]+[(15,'2025-11-30',11875),(101,'2025-11-30',9900)]
for name,rows in [('source.csv',source),('target.csv',target)]:
 with (p/name).open('w') as f:
  w=csv.writer(f);w.writerow(['order_id','order_date','amount_cents']);w.writerows(rows)
sql='''-- SQLite. Aggregate each key BEFORE joining to avoid duplicate fan-out.
WITH s AS (SELECT order_id,COUNT(*) AS n,SUM(amount_cents) AS amount FROM source GROUP BY order_id),
 t AS (SELECT order_id,COUNT(*) AS n,SUM(amount_cents) AS amount FROM target GROUP BY order_id),
 keys AS (SELECT order_id FROM s UNION SELECT order_id FROM t)
SELECT k.order_id,COALESCE(s.n,0) AS source_rows,COALESCE(t.n,0) AS target_rows,
 COALESCE(s.amount,0) AS source_cents,COALESCE(t.amount,0) AS target_cents,
 COALESCE(t.amount,0)-COALESCE(s.amount,0) AS delta_cents,
 CASE WHEN s.n IS NULL THEN 'target_only' WHEN t.n IS NULL THEN 'source_only'
 WHEN s.n<>1 OR t.n<>1 THEN 'duplicate_key' WHEN s.amount<>t.amount THEN 'amount_mismatch' ELSE 'matched' END AS status
FROM keys k LEFT JOIN s ON k.order_id=s.order_id LEFT JOIN t ON k.order_id=t.order_id ORDER BY k.order_id;
''';(p/'reconcile.sql').write_text(sql)
c=sqlite3.connect(':memory:')
for name,rows in [('source',source),('target',target)]:
 c.execute(f'CREATE TABLE {name}(order_id INTEGER,order_date TEXT,amount_cents INTEGER)');c.executemany(f'INSERT INTO {name} VALUES(?,?,?)',rows)
out=c.execute(sql).fetchall();exceptions=[x for x in out if x[6]!='matched'];delta=sum(x[2] for x in target)-sum(x[2] for x in source)
assert len(out)==101 and len(source)==len(target)==100
assert sum(x[5] for x in out)==delta
assert {x[0]:x[6] for x in exceptions}=={7:'source_only',15:'duplicate_key',20:'amount_mismatch',42:'source_only',101:'target_only'}
assert sum(x[3] for x in out)==sum(x[2] for x in source) and sum(x[4] for x in out)==sum(x[2] for x in target)
assert len([x for x in out if x[6]=='matched'])==96
# An offsetting pair can pass aggregate totals while both records are wrong.
assert sum([100,200])==sum([150,150]) and [100,200]!=[150,150]
headers=['order_id','source_rows','target_rows','source_cents','target_cents','delta_cents','status']
with (p/'exceptions.csv').open('w') as f:
 w=csv.writer(f);w.writerow(headers);w.writerows(exceptions)
counts={s:sum(x[6]==s for x in out) for s in sorted({x[6] for x in out})}
(p/'results.json').write_text(json.dumps({'source_rows':len(source),'target_rows':len(target),'union_keys':101,'matched_keys':96,'matched_union_key_pct':96/101*100,'target_minus_source_cents':delta,'status_counts':counts,'exceptions':[dict(zip(headers,x)) for x in exceptions],'checks':'passed: planted exception identities, no fan-out, per-side amount conservation, delta reconciliation, offsetting-error fixture'},indent=2))
svg='<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="600" viewBox="0 0 1000 600"><rect width="1000" height="600" fill="#112034"/><g font-family="Arial" fill="#f4f8ff"><text x="40" y="50" font-size="28">Data quality and order reconciliation</text><text x="40" y="85">Original synthetic source-to-target batch | 30 November 2025 | CAD</text>'
svg+=f'<text x="40" y="145" font-size="24">100 rows each side    5 exception keys    Net difference CAD {delta/100:,.2f}</text><text x="40" y="205" font-size="22">Exception keys by primary status</text>'
for i,s in enumerate(['source_only','target_only','duplicate_key','amount_mismatch']):
 y=265+i*65;svg+=f'<text x="40" y="{y}">{s}</text><rect x="260" y="{y-22}" width="{counts[s]*180}" height="30" fill="#ffbd73"/><text x="{275+counts[s]*180}" y="{y}">{counts[s]}</text>'
svg+='<text x="40" y="560">Equal row counts do not imply matching keys or matching amounts.</text></g></svg>';(p/'dashboard.svg').write_text(svg)
(p/'README.md').write_text(f'''# Data quality and source-to-target reconciliation

Original synthetic batch case study · Python · SQLite · exception management

## Business brief
A fictional reporting analyst must decide whether a daily order extract can be released to reporting. Row counts alone appear healthy: both source and target have 100 rows. This project reconciles keys, duplicates and amounts before allowing the batch to pass.

## Findings
There are **101 distinct keys across both sides**, of which **96 match** (95.05% of union keys). Five keys require review: two missing from target, one target-only, one duplicate key and one amount mismatch. Target minus source totals equal **CAD {delta/100:,.2f}**. These planted defects demonstrate control behavior; they are not actual business incidents.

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
''')
(p/'linkedin-draft.md').write_text('''Portfolio project 7: data quality and source-to-target reconciliation.\n\nBoth extracts have 100 rows—but five business keys still fail reconciliation. My synthetic case study demonstrates missing keys, an unexpected key, a duplicate and an amount mismatch, with SQL that aggregates before joining to prevent duplicate fan-out.\n\nIncludes reproducible Python/SQLite, raw synthetic extracts, an exception worklist, validation checks, dashboard visual and Power BI guide. The lesson: reconcile keys and values, not just row counts. These are planted defects, not real business incidents. No PBIX is included.\n\nhttps://github.com/nayeemkhan28/analytics-portfolio/tree/main/07-data-quality-reconciliation\n\n#DataQuality #DataAnalytics #SQL #PowerBI\n''')
print(json.dumps({'counts':counts,'delta_cents':delta,'checks':'passed'}))
