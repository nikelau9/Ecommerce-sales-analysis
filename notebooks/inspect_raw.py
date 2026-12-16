"""Show a quick summary of every raw CSV file."""

# %% 0. Settings
from pathlib import Path

import pandas as pd

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)

RAW = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "raw"
    / "Maven+Fuzzy+Factory"
)

# %% 1. Find the CSV files
csv_files = sorted(RAW.glob("*.csv"))
if not csv_files:
    raise SystemExit(f"No CSV files in {RAW}: download them first")
print(f"{len(csv_files)} CSV files found")
# %% 2. Summary of each file
for csv_path in csv_files:
    table = pd.read_csv(csv_path)

    size_mb = csv_path.stat().st_size / 1024**2
    print("\n" + "=" * 60)
    print(f"{csv_path.name}  ({size_mb:.1f} MB)")
    print("Rows x columns:", table.shape)
    print("\nColumn types:")
    print(table.dtypes)
    print("\nFirst rows:")
    print(table.head(2))
    print("\nMissing values:")
    print(table.isna().sum())
