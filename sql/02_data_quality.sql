-- Each count should be 0
SELECT 'funnel_order_violation' AS check_name, COUNT(*) AS failures FROM leads
 WHERE is_sql > is_mql OR is_opportunity > is_sql OR is_won > is_opportunity
UNION ALL SELECT 'date_order_violation', COUNT(*) FROM leads
 WHERE mql_date < created_date OR sql_date < mql_date OR opportunity_date < sql_date OR close_date < opportunity_date
UNION ALL SELECT 'value_without_win', COUNT(*) FROM leads WHERE (is_won = 0) <> (deal_value_inr = 0)
UNION ALL SELECT 'unknown_rep', COUNT(*) FROM leads l LEFT JOIN sales_reps r USING (rep_id) WHERE r.rep_id IS NULL;
