# Power BI implementation guide

No PBIX is included or claimed. Import tickets.csv; use Whole number for ticket_id and sla_hours, Text for team and Date/Time for timestamps. Convert empty resolved_at to null before Date/Time conversion. All timestamps represent UTC.

In Power Query, add elapsed_hours for resolved rows using Duration.TotalHours([resolved_at]-[created_at]); otherwise null. Add open_age_hours for open rows using the fixed snapshot #datetime(2025,11,1,0,0,0) minus created_at; otherwise null. Add met_sla integer 1 if elapsed_hours is non-null and <= sla_hours, else 0. Add open_overdue integer 1 if resolved_at is null and open_age_hours > sla_hours, else 0. Retain the fixed cutoff when reproducing the saved results.

```dax
Created Tickets = COUNTROWS(tickets)
Resolved Tickets = COUNT(tickets[resolved_at])
Open Tickets = [Created Tickets] - [Resolved Tickets]
Met SLA = SUM(tickets[met_sla])
Resolved SLA Rate = DIVIDE([Met SLA], [Resolved Tickets])
Open Overdue = SUM(tickets[open_overdue])
```

Cards: created, resolved, open, overdue. Bar chart: team vs Resolved SLA Rate, formatted as percent. Detail table: team, created, resolved, met SLA, open and overdue. Use a team slicer. If adding a date dimension, relate it to created_at's date component and label that the filter selects intake date, not resolution date. Total compliance must be 23/101 = 22.77%. Do not average team compliance percentages. Reconcile every team to results.json and test an empty selection/population returns blank rate. The static SVG is an analysis visual, not an exported Power BI report.
