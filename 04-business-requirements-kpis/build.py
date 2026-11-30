from pathlib import Path
import csv,json,sqlite3,random,datetime
p=Path(__file__).parent;r=random.Random(2830);cut=datetime.datetime(2025,11,1);rows=[]
for i in range(120):
 team=['Billing','Technical','Accounts'][i%3];created=datetime.datetime(2025,10,1)+datetime.timedelta(hours=r.randint(0,719));target={'Billing':24,'Technical':48,'Accounts':24}[team];duration=r.choice([4,12,24,36,60,96]);closed=created+datetime.timedelta(hours=duration);closed=closed if closed<cut and i%7 else None
 rows.append((i+1,team,created.isoformat(),closed.isoformat() if closed else '',target))
with (p/'tickets.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['ticket_id','team','created_at','resolved_at','sla_hours']);w.writerows(rows)
sql='''-- SQLite. Fixed as-of cutoff 2025-11-01T00:00:00; UTC calendar hours.
SELECT team,COUNT(*) AS created,COUNT(NULLIF(resolved_at,'')) AS resolved,
 SUM(CASE WHEN resolved_at<>'' AND ROUND((julianday(resolved_at)-julianday(created_at))*24,6)<=sla_hours THEN 1 ELSE 0 END) AS resolved_within_sla,
 SUM(CASE WHEN resolved_at='' THEN 1 ELSE 0 END) AS open,
 SUM(CASE WHEN resolved_at='' AND ROUND((julianday('2025-11-01T00:00:00')-julianday(created_at))*24,6)>sla_hours THEN 1 ELSE 0 END) AS open_overdue
FROM tickets GROUP BY team ORDER BY team;
''';(p/'analysis.sql').write_text(sql)
c=sqlite3.connect(':memory:');c.execute('CREATE TABLE tickets(ticket_id INTEGER,team TEXT,created_at TEXT,resolved_at TEXT,sla_hours INTEGER)');c.executemany('INSERT INTO tickets VALUES(?,?,?,?,?)',rows);out=c.execute(sql).fetchall()
assert len({x[0] for x in rows})==120
for team,n,res,met,opened,overdue in out:
 a=[x for x in rows if x[1]==team];assert n==res+opened
 assert met==sum(bool(x[3]) and (datetime.datetime.fromisoformat(x[3])-datetime.datetime.fromisoformat(x[2])).total_seconds()/3600<=x[4] for x in a)
 assert overdue==sum(not x[3] and (cut-datetime.datetime.fromisoformat(x[2])).total_seconds()/3600>x[4] for x in a)
assert sum(x[1] for x in out)==120
resolved=sum(x[2] for x in out);met=sum(x[3] for x in out);opened=sum(x[4] for x in out);overdue=sum(x[5] for x in out)
(p/'results.json').write_text(json.dumps({'as_of':cut.isoformat(),'columns':['team','created','resolved','resolved_within_sla','open','open_overdue'],'teams':out,'totals':{'created':120,'resolved':resolved,'met_sla':met,'resolved_sla_pct':100*met/resolved,'open':opened,'open_overdue':overdue},'checks':'passed: unique keys, status reconciliation, Python/SQL SLA boundary and overdue reconciliation, team totals'},indent=2))
svg='<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="600" viewBox="0 0 1000 600"><rect width="1000" height="600" fill="#112033"/><g font-family="Arial" fill="#f5f8ff"><text x="40" y="50" font-size="28">Service operations | KPI reporting</text><text x="40" y="85">Synthetic October 2025 intake | As of 1 November 2025 00:00 UTC</text>'
svg+=f'<text x="40" y="145" font-size="25">120 created    {resolved} resolved    {opened} open    {overdue} open overdue</text><text x="40" y="205" font-size="22">Resolved tickets meeting SLA by team</text>'
for i,(t,n,res,team_met,o,ov) in enumerate(out):
 y=265+i*80;rate=100*team_met/res;svg+=f'<text x="40" y="{y}">{t} ({team_met}/{res})</text><rect x="250" y="{y-22}" width="{rate*6}" height="30" fill="#4ed6b5"/><text x="{265+rate*6}" y="{y}">{rate:.1f}%</text>'
svg+='<text x="40" y="535">Resolved SLA excludes open tickets; overdue backlog is shown separately.</text><text x="40" y="575">Calendar-hour targets are fictional business rules, not contractual service commitments.</text></g></svg>'; (p/'dashboard.svg').write_text(svg)
(p/'README.md').write_text(f'''# Service operations: business requirements and KPI reporting

Original synthetic business analyst case study with a traceable reporting specification and executable SQL.

## Business problem
A fictional support manager needs a consistent weekly service report. Teams currently mix resolved-ticket SLA compliance with open backlog, hiding overdue work. This project defines the reporting contract, builds an illustrative scorecard, and supplies acceptance tests.

## Findings
The October intake contains 120 tickets: {resolved} resolved and {opened} open at 2025-11-01 00:00 UTC. {met}/{resolved} resolved tickets met SLA ({100*met/resolved:.2f}%); {overdue} open tickets were overdue. These are generated scenario results, not actual service performance.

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
''')
print(json.dumps({'resolved':resolved,'met':met,'open':opened,'overdue':overdue,'checks':'passed'}))
