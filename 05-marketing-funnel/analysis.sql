-- SQLite: ratios of sums; currency in CAD cents.
SELECT channel,SUM(impressions),SUM(clicks),SUM(attributed_orders),SUM(spend_cents),SUM(attributed_revenue_cents),
 100.0*SUM(clicks)/NULLIF(SUM(impressions),0) AS ctr_pct,
 100.0*SUM(attributed_orders)/NULLIF(SUM(clicks),0) AS click_to_order_pct,
 SUM(spend_cents)/100.0/NULLIF(SUM(attributed_orders),0) AS cost_per_order_cad,
 1.0*SUM(attributed_revenue_cents)/NULLIF(SUM(spend_cents),0) AS roas
FROM campaigns GROUP BY channel ORDER BY channel;
