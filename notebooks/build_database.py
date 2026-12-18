"""Build the SQLite database from the raw CSV files and check it with SQL."""

# %% 0. Settings
import sqlite3
from pathlib import Path

import pandas as pd

from ecommerce.database import build_database

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "Maven+Fuzzy+Factory"
DB = ROOT / "data" / "ecommerce.db"

# %% 1. Build the database
tables = build_database(RAW, DB)
print(f"\n{len(tables)} tables loaded into {DB}")

# %% 2. Check the number of rows with SQL
connection = sqlite3.connect(DB)
for name in tables:
    query = f"SELECT COUNT(*) AS n_rows FROM {name}"
    result = pd.read_sql(query, connection)
    print(f"{name}: {result['n_rows'].iloc[0]} rows")
connection.close()
