SELECT highest_stage, lost_reason, COUNT(*) AS leads,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (PARTITION BY highest_stage), 1) AS pct_within_stage
FROM leads WHERE is_won = 0 GROUP BY highest_stage, lost_reason ORDER BY highest_stage, leads DESC;
