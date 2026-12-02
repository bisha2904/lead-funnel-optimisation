"""Generate the SYNTHETIC lead funnel dataset (seeded, reproducible)."""
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
rng = np.random.default_rng(42)
N = 12000

# source: (lead mix, quality multiplier, cost per lead INR)
SOURCES = {"Paid Search": (.22, 1.00, 1400), "Paid Social": (.20, .68, 900),
           "Organic Search": (.18, 1.12, 350), "Referral": (.09, 1.45, 600),
           "Webinar": (.11, 1.10, 1100), "Email": (.12, .92, 250),
           "Trade Show": (.08, .98, 3200)}
names = list(SOURCES)
src = rng.choice(names, N, p=[SOURCES[s][0] for s in names])
created = pd.Timestamp("2025-01-01") + pd.to_timedelta(rng.integers(0, 365, N), "D")
region = rng.choice(["North", "South", "East", "West"], N, p=[.28, .32, .15, .25])
industry = rng.choice(["IT Services", "Manufacturing", "BFSI", "Healthcare", "Education", "Retail"], N)
size = rng.choice(["SMB", "Mid-Market", "Enterprise"], N, p=[.58, .30, .12])
reps = pd.DataFrame({"rep_id": [f"R{i:02d}" for i in range(1, 17)],
                     "rep_name": [f"Rep {i:02d}" for i in range(1, 17)],
                     "team": ["Alpha", "Beta", "Gamma", "Delta"] * 4})
rep = rng.choice(reps.rep_id, N)
hours = np.round(np.clip(rng.lognormal(np.log(7), 1.2, N), .1, 168), 1)
quality = np.array([SOURCES[s][1] for s in src])
score = np.clip(rng.normal(48 + 18 * (quality - 1), 17, N).round(), 1, 100).astype(int)
speed = np.select([hours <= 1, hours <= 4, hours <= 24], [1.30, 1.15, .95], .70)
fit = 1 + (score - 50) / 150

def step(prev, p):
    return prev & (rng.random(N) < np.clip(p, 0, .95))

mql = step(np.ones(N, bool), .46 * quality * fit)
sql = step(mql, .50 * speed * fit)
opp = step(sql, .62 * np.where(size == "Enterprise", .9, 1))
won = step(opp, .27 * quality ** .5 * np.where(size == "Enterprise", .8, 1))

def after(prev_date, flag, lo, hi):
    d = prev_date + pd.to_timedelta(rng.integers(lo, hi, N), "D")
    return pd.Series(d).where(flag)

mql_d = after(created, mql, 0, 8)
sql_d = after(pd.DatetimeIndex(mql_d), sql, 1, 15)
opp_d = after(pd.DatetimeIndex(sql_d), opp, 2, 22)
close_d = after(pd.DatetimeIndex(opp_d), opp, 10, 75)  # every opportunity is closed

base = pd.Series(size).map({"SMB": 90000, "Mid-Market": 260000, "Enterprise": 750000}).to_numpy()
value = np.where(won, (base * rng.lognormal(0, .3, N)).round(-3), 0).astype(int)
stage = np.select([won, opp, sql, mql], ["Won", "Opportunity", "SQL", "MQL"], "Lead")
reason = np.full(N, "", dtype=object)
lost = ~won
reason[lost] = rng.choice(["No response", "Budget", "Poor fit", "Competitor", "Timing"],
                          lost.sum(), p=[.30, .22, .22, .12, .14])

leads = pd.DataFrame({
    "lead_id": [f"L{i:06d}" for i in range(1, N + 1)], "created_date": created,
    "source": src, "region": region, "industry": industry, "company_size": size,
    "rep_id": rep, "lead_score": score, "first_response_hours": hours,
    "is_mql": mql.astype(int), "is_sql": sql.astype(int), "is_opportunity": opp.astype(int),
    "is_won": won.astype(int), "mql_date": mql_d, "sql_date": sql_d,
    "opportunity_date": opp_d, "close_date": close_d, "highest_stage": stage,
    "lost_reason": reason, "deal_value_inr": value,
}).sort_values(["created_date", "lead_id"])

month = leads.created_date.dt.to_period("M").dt.to_timestamp()
spend = leads.groupby([month.rename("month"), "source"]).size().rename("n").reset_index()
spend["spend_inr"] = (spend.n * spend.source.map(lambda s: SOURCES[s][2])
                      * rng.uniform(.9, 1.1, len(spend))).round(-2).astype(int)

raw = ROOT / "data/raw"
leads.to_csv(raw / "leads.csv", index=False, date_format="%Y-%m-%d")
spend[["month", "source", "spend_inr"]].to_csv(raw / "marketing_spend.csv", index=False, date_format="%Y-%m-%d")
reps.to_csv(raw / "sales_reps.csv", index=False)
print("Generated", len(leads), "leads")
