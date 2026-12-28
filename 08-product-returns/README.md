# Product returns and refund analysis

Original synthetic retail case study · Python · SQLite · Power BI model guide

## Business brief
A fictional retail operations analyst needs to compare product-category returns using a consistent sale cohort. The decision is where to investigate product descriptions, fit guidance or delivery damage, while keeping quantity return rates distinct from monetary refund rates.

## Findings
150 sale lines contain **391 sold units**; **58 units returned (14.83%)**. Original sales are CAD 40,295.00; refunds are CAD 5,705.00, or **14.16%** of cohort sales value.

|Category|Sold units|Returned units|Unit return %|Refund/sales %|
|---|---:|---:|---:|---:|
|Apparel|131|21|16.03|16.03|
|Electronics|136|18|13.24|13.24|
|Home|124|19|15.32|15.32|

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
