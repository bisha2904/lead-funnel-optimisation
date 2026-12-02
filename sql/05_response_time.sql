SELECT CASE WHEN first_response_hours <= 1 THEN '1) 0-1h'
            WHEN first_response_hours <= 4 THEN '2) 1-4h'
            WHEN first_response_hours <= 24 THEN '3) 4-24h' ELSE '4) >24h' END AS response_band,
       SUM(is_mql) AS mqls, SUM(is_sql) AS sqls,
       ROUND(100.0 * SUM(is_sql) / SUM(is_mql), 1) AS mql_to_sql_pct
FROM leads GROUP BY response_band ORDER BY response_band;
