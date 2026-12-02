"""Load CSVs into SQLite, run every query, save results, fail on data-quality errors."""
import sqlite3
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
db = ROOT / "data/processed/lead_funnel.db"
db.parent.mkdir(parents=True, exist_ok=True)
db.unlink(missing_ok=True)
con = sqlite3.connect(db)
con.executescript((ROOT / "sql/01_schema.sql").read_text())
for t in ["sales_reps", "leads", "marketing_spend"]:
    pd.read_csv(ROOT / f"data/raw/{t}.csv").to_sql(t, con, if_exists="append", index=False)
con.commit()
for f in sorted((ROOT / "sql").glob("0[2-9]*.sql")):
    df = pd.read_sql(f.read_text(), con)
    df.to_csv(ROOT / f"reports/query_results/{f.stem}.csv", index=False)
    if f.stem == "02_data_quality":
        assert df.failures.sum() == 0, df
    print(f"\n== {f.stem} ({len(df)} rows)\n{df.head(16).to_string(index=False)}")
