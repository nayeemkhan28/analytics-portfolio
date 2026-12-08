# Marketing funnel and campaign performance

Reproducible synthetic case study · Python · SQLite · weighted marketing KPIs

## Business brief
A fictional marketing analyst needs to distinguish traffic volume, click-to-order conversion and revenue efficiency before proposing a campaign experiment. Compare channels, identify the largest modeled funnel losses and specify the additional evidence required for budget decisions.

## Findings
- 1,040,889 impressions → 23,427 clicks → 814 attributed orders.
- Spend CAD 29,606.45; attributed revenue CAD 75,772.09; overall ROAS **2.56x**.

|Channel|CTR %|Click-to-order %|Cost/order CAD|ROAS|
|---|---:|---:|---:|---:|
|Display|0.82|0.82|67.36|1.42x|
|Search|3.97|4.62|34.66|2.68x|
|Social|1.98|2.33|38.56|2.43x|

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
