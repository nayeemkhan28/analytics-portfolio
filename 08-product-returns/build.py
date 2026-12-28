from pathlib import Path
import csv,json,random,sqlite3,datetime
p=Path(__file__).parent;r=random.Random(288);sales=[];returns=[]
for i in range(1,151):
 category=['Apparel','Home','Electronics'][i%3];q=r.randint(1,4);price={'Apparel':4500,'Home':8000,'Electronics':18000}[category];date=datetime.date(2025,10,r.randint(1,28));sales.append((i,date.isoformat(),category,q,price,q*price))
 if r.random()<{'Apparel':.3,'Home':.15,'Electronics':.1}[category]:
  units=r.randint(1,q);returns.append((len(returns)+1,i,(date+datetime.timedelta(days=r.randint(1,30))).isoformat(),units,units*price,r.choice(['Fit','Damaged','Changed mind'])))
for name,headers,rows in [('sales.csv',['line_id','sale_date','category','sold_units','unit_price_cents','sales_cents'],sales),('returns.csv',['return_id','line_id','return_date','returned_units','refund_cents','reason'],returns)]:
 with (p/name).open('w') as f:
  w=csv.writer(f);w.writerow(headers);w.writerows(rows)
sql='''-- SQLite. Aggregate returns to sale-line grain before joining.
WITH r AS (SELECT line_id,SUM(returned_units) AS units,SUM(refund_cents) AS refund FROM returns GROUP BY line_id)
SELECT s.category,COUNT(*) AS sale_lines,SUM(s.sold_units) AS sold_units,SUM(s.sales_cents) AS sales_cents,
 SUM(COALESCE(r.units,0)) AS returned_units,SUM(COALESCE(r.refund,0)) AS refund_cents,
 100.0*SUM(COALESCE(r.units,0))/NULLIF(SUM(s.sold_units),0) AS unit_return_pct,
 100.0*SUM(COALESCE(r.refund,0))/NULLIF(SUM(s.sales_cents),0) AS refund_pct
FROM sales s LEFT JOIN r ON s.line_id=r.line_id GROUP BY s.category ORDER BY s.category;
''';(p/'analysis.sql').write_text(sql)
c=sqlite3.connect(':memory:');c.execute('CREATE TABLE sales(line_id INTEGER,sale_date TEXT,category TEXT,sold_units INTEGER,unit_price_cents INTEGER,sales_cents INTEGER)');c.execute('CREATE TABLE returns(return_id INTEGER,line_id INTEGER,return_date TEXT,returned_units INTEGER,refund_cents INTEGER,reason TEXT)');c.executemany('INSERT INTO sales VALUES(?,?,?,?,?,?)',sales);c.executemany('INSERT INTO returns VALUES(?,?,?,?,?,?)',returns);out=c.execute(sql).fetchall()
lookup={x[0]:x for x in sales};assert len(lookup)==150 and len({x[0] for x in returns})==len(returns)
assert all(x[1] in lookup and 0<x[3]<=lookup[x[1]][3] and x[4]==x[3]*lookup[x[1]][4] and x[2]>=lookup[x[1]][1] for x in returns)
assert all(sum(y[3] for y in returns if y[1]==x[0])<=x[3] for x in sales)
sold=sum(x[3] for x in sales);revenue=sum(x[5] for x in sales);ret=sum(x[3] for x in returns);refund=sum(x[4] for x in returns)
assert sum(x[2] for x in out)==sold and sum(x[3] for x in out)==revenue and sum(x[4] for x in out)==ret and sum(x[5] for x in out)==refund
assert c.execute('SELECT 1.0/NULLIF(0,0)').fetchone()[0] is None
(p/'results.json').write_text(json.dumps({'columns':['category','sale_lines','sold_units','sales_cents','returned_units','refund_cents','unit_return_pct','refund_pct'],'categories':out,'totals':{'sale_lines':150,'return_events':len(returns),'sold_units':sold,'sales_cents':revenue,'returned_units':ret,'refund_cents':refund,'unit_return_pct':100*ret/sold,'refund_pct':100*refund/revenue},'checks':'passed: unique keys, return foreign keys, quantity and refund bounds, date ordering, aggregate conservation, zero-denominator fixture'},indent=2))
svg='<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="600" viewBox="0 0 1000 600"><rect width="1000" height="600" fill="#112034"/><g font-family="Arial" fill="#f5f8ff"><text x="40" y="50" font-size="28">Product returns and refund analysis</text><text x="40" y="85">Synthetic October 2025 sale cohort | 30-day return window | CAD</text>'
svg+=f'<text x="40" y="145" font-size="24">{sold} units sold    {ret} returned    CAD {refund/100:,.2f} refunded</text><text x="40" y="205" font-size="22">Returned units / sold units by category</text>'
for i,x in enumerate(out):
 y=265+i*80;svg+=f'<text x="40" y="{y}">{x[0]}</text><rect x="230" y="{y-22}" width="{x[6]*16}" height="30" fill="#ffbd73"/><text x="{245+x[6]*16}" y="{y}">{x[6]:.1f}%</text>'
svg+='<text x="40" y="535">Returns link back to the original sale cohort; revenue is not compared to refund-date sales.</text><text x="40" y="575">Illustrative data; refunds exclude tax, fees, shipping and return-processing costs.</text></g></svg>';(p/'dashboard.svg').write_text(svg)
(p/'README.md').write_text(f'''# Product returns and refund analysis

Original synthetic retail case study · Python · SQLite · Power BI model guide

## Business brief
A fictional retail operations analyst needs to compare product-category returns using a consistent sale cohort. The decision is where to investigate product descriptions, fit guidance or delivery damage, while keeping quantity return rates distinct from monetary refund rates.

## Findings
150 sale lines contain **{sold} sold units**; **{ret} units returned ({100*ret/sold:.2f}%)**. Original sales are CAD {revenue/100:,.2f}; refunds are CAD {refund/100:,.2f}, or **{100*refund/revenue:.2f}%** of cohort sales value.

|Category|Sold units|Returned units|Unit return %|Refund/sales %|
|---|---:|---:|---:|---:|
'''+''.join(f'|{x[0]}|{x[2]}|{x[4]}|{x[6]:.2f}|{x[7]:.2f}|\n' for x in out)+'''
![Return scorecard](dashboard.svg)

## Recommendations and limits
Investigate Apparel first in this scenario, checking sizing guidance and product expectations before testing changes. Reason labels are randomly assigned illustrative codes, so they cannot establish root causes. Category return probabilities are programmed, not real business evidence. Refund value is not profit loss: product recovery, taxes, fees, shipping, processing expense and margin are absent. Customers and order-level keys are absent; this analysis cannot calculate customer or order return rates.

## Cohort and metric contract
Sales span October 1–28, 2025. Every sale has a complete 30-calendar-day modeled return window, observed through November 27 inclusive. Returned units / sold units and refund cents / original sales cents use the same original-sale cohort. This is not a return-date cash-flow report. Returns are full unit-price refunds with no exchanges; missing return rows mean no recorded return in the modeled window. Aggregate returns by sale line before joining to preserve sales denominators if multiple events occur. Totals are ratios of sums, not mean category rates.

## Reproduce and validate
Run `python3 build.py` with Python 3 standard library only. Seed 288 regenerates full sales.csv, returns.csv, analysis.sql, results.json, dashboard.svg and README. SQL runs in SQLite. Assertions check unique sale and return keys, return-to-sale foreign keys, aggregate returned units within sold quantity, correct unit-price refunds, date ordering, category-to-total conservation and zero denominators. All data is original synthetic material with no personal information or external dataset dependency.

## Data dictionary
|Table/field|Meaning|
|---|---|
|sales.line_id|Unique original sale-line key|
|sales.sale_date|ISO original sale date|
|sales.category|Apparel, Home or Electronics|
|sales.sold_units|Quantity sold, integer 1–4|
|sales.unit_price_cents|Original unit price, CAD cents|
|sales.sales_cents|Quantity times unit price|
|returns.return_id|Unique return-event key|
|returns.line_id|Foreign key to original sale line|
|returns.return_date|ISO return date within 1–30 days of sale|
|returns.returned_units|Quantity returned in this event|
|returns.refund_cents|Returned units times original unit price|
|returns.reason|Random illustrative reason label|

## Power BI implementation
No PBIX is included or claimed. Import sales.csv and returns.csv. Set date fields to Date and quantities/keys/cents to Whole number. Relate sales[line_id] one-to-many to returns[line_id], single direction from sales to returns. Use category and sale_date slicers from sales; avoid return_date slicers for cohort-rate comparisons because they truncate observed returns without adjusting the sales population.

```dax
Sold Units = SUM(sales[sold_units])
Returned Units = SUM(returns[returned_units])
Original Sales = DIVIDE(SUM(sales[sales_cents]),100)
Refunds = DIVIDE(SUM(returns[refund_cents]),100)
Unit Return Rate = DIVIDE([Returned Units],[Sold Units])
Refund Rate = DIVIDE([Refunds],[Original Sales])
```

Cards: sold units, returned units, refunds and both rates. Category bars for unit return rate; table for category counts and refund value. Acceptance: totals and categories match results.json, category filters propagate to returns, no sales denominator duplication, zero denominators return blank. Production rolling cohorts need explicit return-window maturity logic. dashboard.svg is a static analysis visual, not a Power BI export.
''')
(p/'linkedin-draft.md').write_text(f'''Portfolio project 8: product returns and refund analysis.\n\nUsing original synthetic retail data, I linked return events to their original sale cohort: {ret} of {sold} units returned ({100*ret/sold:.2f}%). Refunds represented {100*refund/revenue:.2f}% of original sales value.\n\nThe project demonstrates cohort maturity, quantity versus value rates, and aggregation before joining to protect sales denominators. Includes reproducible Python/SQLite, validation checks, dashboard visual and a Power BI guide.\n\nFigures are illustrative, not real retailer results; no PBIX is included.\n\nhttps://github.com/nayeemkhan28/analytics-portfolio/tree/main/08-product-returns\n\n#DataAnalytics #RetailAnalytics #SQL #PowerBI\n''')
print(json.dumps({'sold':sold,'returned':ret,'refund_cents':refund,'checks':'passed'}))
