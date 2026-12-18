"""Load the raw CSV files into a SQLite database."""

import sqlite3
from pathlib import Path

import pandas as pd


def build_database(raw_dir: Path, db_path: Path) -> list[str]:
    """Load every CSV file of raw_dir into a SQLite database.

    Each file becomes a table with the file name (without .csv).
    Existing tables are replaced, so running it twice gives the same result.

    Parameters
    ----------
    raw_dir : Path
        Folder with the CSV files.
    db_path : Path
        SQLite file to create or update.

    Returns
    -------
    list[str]
        Names of the tables loaded.

    Raises
    ------
    FileNotFoundError
        If raw_dir has no CSV files.
    """
    # 1. Find the CSV files
    csv_files = sorted(raw_dir.glob("*.csv"))
    if not csv_files:
        raise FileNotFoundError(f"No CSV files in {raw_dir}")

    # 2. Open the database (creating its folder if needed)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(db_path)

    # 3. One table per CSV file
    tables = []
    for csv_path in csv_files:
        table = pd.read_csv(csv_path)
        table.to_sql(
            csv_path.stem, connection, if_exists="replace", index=False
        )
        print(f"{csv_path.stem}: {len(table)} rows")
        tables.append(csv_path.stem)

    # 4. Close the database
    connection.close()

    # 5. Return what was loaded
    return tables


if __name__ == "__main__":
    # Quick test with F5 (it does not run when the module is imported)
    ROOT = Path(__file__).resolve().parents[2]
    RAW = ROOT / "data" / "raw" / "Maven+Fuzzy+Factory"
    DB = ROOT / "data" / "ecommerce.db"
    print(build_database(RAW, DB))


def describe_schema(connection: sqlite3.Connection) -> pd.DataFrame:
    """List every table of the database with its columns and types.

    Returns
    -------
    pd.DataFrame
        One row per column, with the columns "table", "column" and "type".
    """
    query = "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name"
    tables = pd.read_sql(query, connection)["name"]

    parts = []
    for name in tables:
        info = pd.read_sql(f"PRAGMA table_info({name})", connection)
        parts.append(
            pd.DataFrame(
                {"table": name, "column": info["name"], "type": info["type"]}
            )
        )
    return pd.concat(parts, ignore_index=True)
