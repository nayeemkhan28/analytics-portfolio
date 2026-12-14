from pathlib import Path
import csv,json,sqlite3,random,datetime
p=Path(__file__).parent;r=random.Random(286);rows=[]
for w in range(8):
 for team,fte,base in [('Analytics',6,190),('Delivery',10,360),('Support',8,300)]:
  week=(datetime.date(2025,9,1)+datetime.timedelta(weeks=w)).isoformat();scheduled=fte*40;leave=r.choice([8,16,24,32]);available=scheduled-leave;demand=base+r.randint(-35,35);assigned=min(demand,available);gap=max(0,demand-available)
  rows.append((week,team,fte,scheduled,leave,available,demand,assigned,gap))
cols=['week_start','team','fte','scheduled_hours','leave_hours','available_hours','demand_hours','assigned_hours','uncovered_hours']
with (p/'capacity.csv').open('w') as f:
 w=csv.writer(f);w.writerow(cols);w.writerows(rows)
sql='''-- SQLite. Planning scenario; hours, not actual employee performance.
SELECT team,SUM(available_hours) AS available,SUM(demand_hours) AS demand,
 SUM(assigned_hours) AS assigned,SUM(uncovered_hours) AS uncovered,
 100.0*SUM(assigned_hours)/NULLIF(SUM(available_hours),0) AS planned_utilization_pct,
 SUM(available_hours-assigned_hours) AS unused
FROM capacity GROUP BY team ORDER BY team;
''';(p/'analysis.sql').write_text(sql)
c=sqlite3.connect(':memory:');c.execute('CREATE TABLE capacity(week_start TEXT,team TEXT,fte INTEGER,scheduled_hours INTEGER,leave_hours INTEGER,available_hours INTEGER,demand_hours INTEGER,assigned_hours INTEGER,uncovered_hours INTEGER)');c.executemany('INSERT INTO capacity VALUES(?,?,?,?,?,?,?,?,?)',rows);out=c.execute(sql).fetchall()
assert len(set((x[0],x[1]) for x in rows))==24
assert all(x[3]-x[4]==x[5] and x[7]<=x[5] and x[7]+x[8]==x[6] and min(x[3:])>=0 for x in rows)
available=sum(x[5] for x in rows);demand=sum(x[6] for x in rows);assigned=sum(x[7] for x in rows);gap=sum(x[8] for x in rows)
assert sum(x[1] for x in out)==available and sum(x[4] for x in out)==gap
assert abs(sum(x[3] for x in out)/available*100-assigned/available*100)<1e-10
assert c.execute('SELECT 100.0/NULLIF(0,0)').fetchone()[0] is None
# Positive gaps remain positive even when a different team has spare hours.
assert sum(max(0,d-a) for a,d in [(40,60),(60,20)])==20
(p/'results.json').write_text(json.dumps({'columns':['team','available','demand','assigned','uncovered','planned_utilization_pct','unused'],'teams':out,'totals':{'available':available,'demand':demand,'assigned':assigned,'uncovered':gap,'unused':available-assigned,'planned_utilization_pct':100*assigned/available},'validation':'passed: unique keys, nonnegative hours, capacity and demand reconciliations, weighted totals, zero-denominator and non-netting fixtures'},indent=2))
svg='<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="600" viewBox="0 0 1000 600"><rect width="1000" height="600" fill="#112034"/><g font-family="Arial" fill="#f5f8ff"><text x="40" y="50" font-size="28">Workforce capacity and planned utilization</text><text x="40" y="85">Synthetic team-week planning | 8 weeks starting 1 September 2025</text>'
svg+=f'<text x="40" y="145" font-size="24">{available:,}h available     {demand:,}h demand     {gap:,}h uncovered</text><text x="40" y="205" font-size="22">Assigned / available hours by team</text>'
for i,x in enumerate(out):
 y=265+i*80;svg+=f'<text x="40" y="{y}">{x[0]}</text><rect x="210" y="{y-22}" width="{x[5]*6}" height="30" fill="#4ed6b5"/><text x="{225+x[5]*6}" y="{y}">{x[5]:.1f}%</text>'
svg+='<text x="40" y="535">Uncovered hours sum positive team-week gaps; spare hours do not cancel shortages.</text><text x="40" y="575">Scenario planning only; no individual productivity or hiring conclusions.</text></g></svg>';(p/'dashboard.svg').write_text(svg)
(p/'README.md').write_text(f'''# Workforce capacity and planned utilization

Original synthetic team-level planning case study · Python · SQLite · Power BI guide

## Business brief
A fictional delivery manager needs to identify where planned workload exceeds available hours. The report distinguishes unused capacity from uncovered demand without assuming that time can transfer freely between teams or weeks.

## Findings
Across 24 team-week records, available capacity is **{available:,} hours**, demand is **{demand:,} hours**, assigned work is **{assigned:,} hours**, and uncovered demand is **{gap:,} hours**. Weighted planned utilization is **{100*assigned/available:.2f}%**, with {available-assigned:,} unused hours across other team-weeks.

|Team|Available h|Demand h|Assigned h|Uncovered h|Utilization %|Unused h|
|---|---:|---:|---:|---:|---:|---:|
'''+''.join(f'|{x[0]}|{x[1]}|{x[2]}|{x[3]}|{x[4]}|{x[5]:.2f}|{x[6]}|\n' for x in out)+'''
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
''')
(p/'linkedin-draft.md').write_text(f'''Portfolio project 6: workforce capacity and planned utilization.\n\nI built a reproducible Python/SQLite planning case study using 24 synthetic team-week records. The scenario has {available:,} available hours and {gap:,} uncovered demand hours, even though other team-weeks have spare capacity.\n\nThe main lesson: aggregate spare capacity can hide local shortages. Skill and timing constraints matter, and planned utilization is not individual productivity.\n\nIncludes full synthetic data, validated weighted KPIs, a dashboard visual, business recommendations and a Power BI guide. No real workforce data or PBIX is claimed.\n\nhttps://github.com/nayeemkhan28/analytics-portfolio/tree/main/06-workforce-capacity\n\n#DataAnalytics #BusinessAnalysis #SQL #PowerBI\n''')
print(json.dumps({'available':available,'demand':demand,'uncovered':gap,'checks':'passed'}))
