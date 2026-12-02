WITH t AS (SELECT COUNT(*) l, SUM(is_mql) m, SUM(is_sql) s, SUM(is_opportunity) o, SUM(is_won) w FROM leads),
f(stage_no, stage, n) AS (
  SELECT 1,'Lead',l FROM t UNION ALL SELECT 2,'MQL',m FROM t UNION ALL SELECT 3,'SQL',s FROM t
  UNION ALL SELECT 4,'Opportunity',o FROM t UNION ALL SELECT 5,'Won',w FROM t)
SELECT stage, n AS leads,
       ROUND(100.0 * n / LAG(n) OVER (ORDER BY stage_no), 1) AS pct_of_previous,
       ROUND(100.0 * n / FIRST_VALUE(n) OVER (ORDER BY stage_no), 1) AS pct_of_leads
FROM f ORDER BY stage_no;
