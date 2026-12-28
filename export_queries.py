# exporting the SQL queries files to cleaned processed CSV files
import os
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parent
SQL_DIR = ROOT / "sql"
OUT_DIR = ROOT / "data" / "processed"

load_dotenv(ROOT / ".env", override=True)
database_url = os.getenv("DATABASE_URL")
if not database_url:
    raise RuntimeError(f"DATABASE_URL is missing from {ROOT / '.env'}")

sql_files = sorted(SQL_DIR.glob("act*.sql"))
if not sql_files:
    raise FileNotFoundError(f"No act*.sql files found in {SQL_DIR}")

OUT_DIR.mkdir(parents=True, exist_ok=True)
engine = create_engine(database_url)

with engine.connect() as conn:
    for sql_file in sql_files:
        query = sql_file.read_text(encoding="utf-8")
        df = pd.read_sql(text(query), conn)
        output_path = OUT_DIR / f"{sql_file.stem}.csv"
        df.to_csv(output_path, index=False, encoding="utf-8")
        print(f"Exported {sql_file.name} -> {output_path} ({len(df)} rows)")

    events_df = pd.read_sql(text("SELECT * FROM events"), conn)
    events_path = OUT_DIR / "events.csv"
    events_df.to_csv(events_path, index=False, encoding="utf-8")
    print(f"Exported events -> {events_path} ({len(events_df)} rows)")
