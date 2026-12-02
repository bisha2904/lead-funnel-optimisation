-- SQLite. Tables are loaded from data/raw/*.csv by scripts/run_sql.py
DROP TABLE IF EXISTS leads;
DROP TABLE IF EXISTS marketing_spend;
DROP TABLE IF EXISTS sales_reps;
CREATE TABLE sales_reps (rep_id TEXT PRIMARY KEY, rep_name TEXT NOT NULL, team TEXT NOT NULL);
CREATE TABLE leads (
  lead_id TEXT PRIMARY KEY, created_date TEXT NOT NULL, source TEXT NOT NULL, region TEXT,
  industry TEXT, company_size TEXT, rep_id TEXT REFERENCES sales_reps(rep_id),
  lead_score INTEGER, first_response_hours REAL,
  is_mql INTEGER, is_sql INTEGER, is_opportunity INTEGER, is_won INTEGER,
  mql_date TEXT, sql_date TEXT, opportunity_date TEXT, close_date TEXT,
  highest_stage TEXT, lost_reason TEXT, deal_value_inr INTEGER);
CREATE TABLE marketing_spend (month TEXT, source TEXT, spend_inr INTEGER, PRIMARY KEY (month, source));
