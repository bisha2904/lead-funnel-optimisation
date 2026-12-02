SELECT r.team, r.rep_name, COUNT(*) AS leads,
       ROUND(AVG(first_response_hours), 1) AS avg_response_hours,
       ROUND(100.0 * SUM(is_won) / COUNT(*), 2) AS win_rate_pct, SUM(deal_value_inr) AS revenue
FROM leads l JOIN sales_reps r USING (rep_id) GROUP BY r.team, r.rep_name ORDER BY revenue DESC;
