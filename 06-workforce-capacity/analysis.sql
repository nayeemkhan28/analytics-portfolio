-- SQLite. Planning scenario; hours, not actual employee performance.
SELECT team,SUM(available_hours) AS available,SUM(demand_hours) AS demand,
 SUM(assigned_hours) AS assigned,SUM(uncovered_hours) AS uncovered,
 100.0*SUM(assigned_hours)/NULLIF(SUM(available_hours),0) AS planned_utilization_pct,
 SUM(available_hours-assigned_hours) AS unused
FROM capacity GROUP BY team ORDER BY team;
