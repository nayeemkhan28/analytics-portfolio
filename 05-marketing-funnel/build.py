from pathlib import Path
import csv,json,sqlite3,random
p=Path(__file__).parent;r=random.Random(285);rows=[]
for day in range(1,29):
 for channel,ctr,cvr,cpc in [('Search',.04,.05,160),('Social',.02,.025,90),('Display',.008,.015,55)]:
  impressions=r.randint(8000,16000);clicks=int(impressions*ctr*r.uniform(.8,1.2));orders=int(clicks*cvr*r.uniform(.7,1.3));spend=clicks*cpc;revenue=orders*r.randint(7000,12000)
  rows.append((f'2025-11-{day:02d}',channel,impressions,clicks,orders,spend,revenue))
cols=['date','channel','impressions','clicks','attributed_orders','spend_cents','attributed_revenue_cents']
with (p/'campaigns.csv').open('w') as f:
 w=csv.writer(f);w.writerow(cols);w.writerows(rows)
sql='''-- SQLite: ratios of sums; currency in CAD cents.
SELECT channel,SUM(impressions),SUM(clicks),SUM(attributed_orders),SUM(spend_cents),SUM(attributed_revenue_cents),
 100.0*SUM(clicks)/NULLIF(SUM(impressions),0) AS ctr_pct,
 100.0*SUM(attributed_orders)/NULLIF(SUM(clicks),0) AS click_to_order_pct,
 SUM(spend_cents)/100.0/NULLIF(SUM(attributed_orders),0) AS cost_per_order_cad,
 1.0*SUM(attributed_revenue_cents)/NULLIF(SUM(spend_cents),0) AS roas
FROM campaigns GROUP BY channel ORDER BY channel;
''';(p/'analysis.sql').write_text(sql)
c=sqlite3.connect(':memory:');c.execute('CREATE TABLE campaigns(date TEXT,channel TEXT,impressions INTEGER,clicks INTEGER,attributed_orders INTEGER,spend_cents INTEGER,attributed_revenue_cents INTEGER)');c.executemany('INSERT INTO campaigns VALUES(?,?,?,?,?,?,?)',rows);out=c.execute(sql).fetchall()
assert len(set((x[0],x[1]) for x in rows))==84
assert all(0<=x[4]<=x[3]<=x[2] and x[5]>=0 and x[6]>=0 for x in rows)
totals=[sum(x[i] for x in rows) for i in range(2,7)]
assert all(sum(x[i+1] for x in out)==totals[i] for i in range(5))
for x in out:
 a=[z for z in rows if z[1]==x[0]];assert abs(x[9]-sum(z[6] for z in a)/sum(z[5] for z in a))<1e-12
assert c.execute('SELECT 1.0/NULLIF(0,0)').fetchone()[0] is None
imp,click,orders,spend,revenue=totals;roas=revenue/spend
(p/'results.json').write_text(json.dumps({'columns':['channel','impressions','clicks','orders','spend_cents','revenue_cents','ctr_pct','click_to_order_pct','cost_per_order_cad','roas'],'channels':out,'totals':dict(zip(['impressions','clicks','orders','spend_cents','revenue_cents'],totals)),'roas':roas,'validation':'passed: 84 unique date-channel keys, funnel bounds, monetary bounds, channel-total reconciliation, independent ROAS and zero-denominator fixture'},indent=2))
svg='<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="600" viewBox="0 0 1000 600"><rect width="1000" height="600" fill="#112034"/><g font-family="Arial" fill="#f4f7ff"><text x="40" y="50" font-size="28">Marketing funnel and campaign performance</text><text x="40" y="85">Original synthetic scenario | 1–28 November 2025 | CAD</text>'
svg+=f'<text x="40" y="145" font-size="25">Spend ${spend/100:,.0f}     Attributed sales ${revenue/100:,.0f}     ROAS {roas:.2f}x</text><text x="40" y="205" font-size="22">Attributed revenue / advertising spend by channel</text>'
for i,x in enumerate(out):
 y=265+80*i;svg+=f'<text x="40" y="{y}">{x[0]}</text><rect x="200" y="{y-23}" width="{x[9]*100}" height="32" fill="#4ed6b5"/><text x="{215+x[9]*100}" y="{y}">{x[9]:.2f}x</text>'
svg+='<text x="40" y="535">ROAS is attributed revenue efficiency, not profit or incremental causal lift.</text><text x="40" y="575">Synthetic channel differences are built into the generator; no real campaign claims.</text></g></svg>';(p/'dashboard.svg').write_text(svg)
(p/'README.md').write_text(f'''# Marketing funnel and campaign performance

Reproducible synthetic case study · Python · SQLite · weighted marketing KPIs

## Business brief
A fictional marketing analyst needs to distinguish traffic volume, click-to-order conversion and revenue efficiency before proposing a campaign experiment. Compare channels, identify the largest modeled funnel losses and specify the additional evidence required for budget decisions.

## Findings
- {imp:,} impressions → {click:,} clicks → {orders:,} attributed orders.
- Spend CAD {spend/100:,.2f}; attributed revenue CAD {revenue/100:,.2f}; overall ROAS **{roas:.2f}x**.

|Channel|CTR %|Click-to-order %|Cost/order CAD|ROAS|
|---|---:|---:|---:|---:|
'''+''.join(f'|{x[0]}|{x[6]:.2f}|{x[7]:.2f}|{x[8]:.2f}|{x[9]:.2f}x|\n' for x in out)+'''
![Campaign scorecard](dashboard.svg)

## Recommendations and limits
Investigate Display's modeled click and conversion rates before scaling, checking placement quality and landing-page relevance. Run a controlled experiment with prespecified conversion and contribution-margin outcomes. Do not move budget solely from this comparison: channel behavior is explicitly programmed, and neither causal lift nor marginal returns can be inferred. ROAS excludes product cost, refunds, tax, fulfillment and operating expense; it is not ROI or profit. Cost per order is not customer acquisition cost because customers and new-customer flags are absent.

## KPI and attribution contract
CTR = SUM(clicks)/SUM(impressions). Click-to-order = SUM(attributed_orders)/SUM(clicks). Cost per attributed order = SUM(spend_cents)/100/SUM(orders). ROAS = SUM(attributed_revenue_cents)/SUM(spend_cents). Use ratios of totals rather than averages of daily ratios; empty or zero denominators return blank/null. All currency is CAD, integer cents.

This fictional dataset assigns each order to exactly one channel and date, with no view-through credit or overlap. It does not implement real multi-touch attribution, conversion windows or tracking delays. One row represents a date-channel aggregate, not a user journey; impressions and clicks are event counts, not unique people. Data covers 28 days, not all November.

## Reproduction and validation
Run `python3 build.py` with Python 3 standard library only. Seed 285 regenerates the full campaigns.csv, analysis.sql, results.json, dashboard.svg and README. The script loads SQLite and checks 84 unique date-channel keys, funnel and monetary bounds, channel-to-total reconciliation, independently calculated ROAS and a zero-denominator fixture. No packages or external datasets are required. All records are original synthetic data with no personal information. Channel-specific rate and cost assumptions appear in build.py.

## Data dictionary
|Field|Meaning|
|---|---|
|date|ISO activity/report date, 2025-11-01 through 2025-11-28|
|channel|Search, Social or Display; mutually exclusive attribution|
|impressions|Ad delivery events|
|clicks|Click events; subset count of modeled impressions|
|attributed_orders|Attributed purchase events, not unique customers|
|spend_cents|Advertising spend in integer CAD cents|
|attributed_revenue_cents|Modeled attributed order revenue in CAD cents|

## Power BI guide
No PBIX is included or claimed. Import campaigns.csv. Set date to Date; channel to Text and count/cents columns to Whole number. Relate a date dimension one-to-many to campaigns[date]. Add these measures, with percent formatting for CTR and conversion, currency for spend and cost/order:

```dax
Spend = DIVIDE(SUM(campaigns[spend_cents]),100)
Attributed Revenue = DIVIDE(SUM(campaigns[attributed_revenue_cents]),100)
CTR = DIVIDE(SUM(campaigns[clicks]),SUM(campaigns[impressions]))
Click to Order = DIVIDE(SUM(campaigns[attributed_orders]),SUM(campaigns[clicks]))
Cost per Order = DIVIDE([Spend],SUM(campaigns[attributed_orders]))
ROAS = DIVIDE([Attributed Revenue],[Spend])
```

Build cards for spend, attributed revenue, orders and ROAS; channel ROAS bars; date trend; funnel counts and channel/date slicers. Acceptance: totals and each channel match results.json, empty denominators remain blank, slicers retain ratio-of-sums behavior. dashboard.svg is a static analysis visual, not a Power BI export. Attribution assumptions must be visible in a production report.
''')
(p/'linkedin-draft.md').write_text(f'''Portfolio project 5: marketing funnel and campaign performance.\n\nUsing original synthetic data, I analyzed {imp:,} impressions, {click:,} clicks and {orders:,} attributed orders. Modeled overall ROAS was {roas:.2f}x.\n\nThe project includes reproducible Python/SQLite, validated weighted KPIs, a dashboard visual and Power BI build guide. A key distinction: attributed ROAS is neither profit nor proof of incremental impact. Budget decisions need controlled experiments and contribution economics.\n\nThese are illustrative results, not real campaign performance. No PBIX is included.\n\nhttps://github.com/nayeemkhan28/analytics-portfolio/tree/main/05-marketing-funnel\n\n#DataAnalytics #MarketingAnalytics #SQL #PowerBI\n''')
print(json.dumps({'totals':totals,'roas':roas,'checks':'passed'}))
