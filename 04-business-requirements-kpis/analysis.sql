-- SQLite. Fixed as-of cutoff 2025-11-01T00:00:00; UTC calendar hours.
SELECT team,COUNT(*) AS created,COUNT(NULLIF(resolved_at,'')) AS resolved,
 SUM(CASE WHEN resolved_at<>'' AND ROUND((julianday(resolved_at)-julianday(created_at))*24,6)<=sla_hours THEN 1 ELSE 0 END) AS resolved_within_sla,
 SUM(CASE WHEN resolved_at='' THEN 1 ELSE 0 END) AS open,
 SUM(CASE WHEN resolved_at='' AND ROUND((julianday('2025-11-01T00:00:00')-julianday(created_at))*24,6)>sla_hours THEN 1 ELSE 0 END) AS open_overdue
FROM tickets GROUP BY team ORDER BY team;
