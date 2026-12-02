SELECT company_size, region, COUNT(*) AS leads, SUM(is_won) AS won,
       ROUND(100.0 * SUM(is_won) / COUNT(*), 2) AS win_rate_pct, SUM(deal_value_inr) AS revenue
FROM leads GROUP BY company_size, region ORDER BY revenue DESC;
