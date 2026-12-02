SELECT substr(created_date, 1, 7) AS cohort_month, COUNT(*) AS leads, SUM(is_mql) AS mqls,
       SUM(is_won) AS won, ROUND(100.0 * SUM(is_won) / COUNT(*), 2) AS win_rate_pct,
       SUM(deal_value_inr) AS revenue
FROM leads GROUP BY cohort_month ORDER BY cohort_month;
