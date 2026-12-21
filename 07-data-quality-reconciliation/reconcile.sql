-- SQLite. Aggregate each key BEFORE joining to avoid duplicate fan-out.
WITH s AS (SELECT order_id,COUNT(*) AS n,SUM(amount_cents) AS amount FROM source GROUP BY order_id),
 t AS (SELECT order_id,COUNT(*) AS n,SUM(amount_cents) AS amount FROM target GROUP BY order_id),
 keys AS (SELECT order_id FROM s UNION SELECT order_id FROM t)
SELECT k.order_id,COALESCE(s.n,0) AS source_rows,COALESCE(t.n,0) AS target_rows,
 COALESCE(s.amount,0) AS source_cents,COALESCE(t.amount,0) AS target_cents,
 COALESCE(t.amount,0)-COALESCE(s.amount,0) AS delta_cents,
 CASE WHEN s.n IS NULL THEN 'target_only' WHEN t.n IS NULL THEN 'source_only'
 WHEN s.n<>1 OR t.n<>1 THEN 'duplicate_key' WHEN s.amount<>t.amount THEN 'amount_mismatch' ELSE 'matched' END AS status
FROM keys k LEFT JOIN s ON k.order_id=s.order_id LEFT JOIN t ON k.order_id=t.order_id ORDER BY k.order_id;
