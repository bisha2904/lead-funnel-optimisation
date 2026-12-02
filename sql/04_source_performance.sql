WITH p AS (SELECT source, COUNT(*) leads, SUM(is_mql) mqls, SUM(is_won) won, SUM(deal_value_inr) revenue
           FROM leads GROUP BY source),
c AS (SELECT source, SUM(spend_inr) spend FROM marketing_spend GROUP BY source)
SELECT p.source, leads, mqls, won,
       ROUND(100.0 * won / leads, 2) AS win_rate_pct, spend, revenue,
       ROUND(1.0 * spend / leads, 0) AS cost_per_lead,
       ROUND(1.0 * spend / NULLIF(won, 0), 0) AS cost_per_win,
       ROUND(1.0 * revenue / NULLIF(spend, 0), 2) AS revenue_to_spend
FROM p JOIN c USING (source) ORDER BY revenue_to_spend DESC;
