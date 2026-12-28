-- SQLite. Aggregate returns to sale-line grain before joining.
WITH r AS (SELECT line_id,SUM(returned_units) AS units,SUM(refund_cents) AS refund FROM returns GROUP BY line_id)
SELECT s.category,COUNT(*) AS sale_lines,SUM(s.sold_units) AS sold_units,SUM(s.sales_cents) AS sales_cents,
 SUM(COALESCE(r.units,0)) AS returned_units,SUM(COALESCE(r.refund,0)) AS refund_cents,
 100.0*SUM(COALESCE(r.units,0))/NULLIF(SUM(s.sold_units),0) AS unit_return_pct,
 100.0*SUM(COALESCE(r.refund,0))/NULLIF(SUM(s.sales_cents),0) AS refund_pct
FROM sales s LEFT JOIN r ON s.line_id=r.line_id GROUP BY s.category ORDER BY s.category;
