# Data dictionary

## leads.csv (one row per lead)
| Column | Meaning |
|---|---|
| lead_id | Unique ID |
| created_date | Date the lead was captured (2025) |
| source | Marketing channel |
| region, industry, company_size | Lead attributes |
| rep_id | Assigned sales rep |
| lead_score | 1-100 score |
| first_response_hours | Hours until first response |
| is_mql, is_sql, is_opportunity, is_won | 1 if the stage was reached |
| mql_date, sql_date, opportunity_date, close_date | Stage dates; blank if not reached |
| highest_stage | Furthest stage reached |
| lost_reason | Reason for non-won leads |
| deal_value_inr | Won value in INR, otherwise 0 |

All opportunities are closed (won or lost); close dates can fall in 2026.

## marketing_spend.csv
`month`, `source`, `spend_inr`

## sales_reps.csv
`rep_id`, `rep_name`, `team`
