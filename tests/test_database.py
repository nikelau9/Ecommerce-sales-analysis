"""Tests for loading the raw CSV files into SQLite."""

import sqlite3

import pandas as pd
import pytest

from ecommerce.database import build_database


def make_raw_dir(folder):
    """Write two small CSV files, like the Maven ones, into folder."""
    folder.mkdir()
    pd.DataFrame(
        {
            "order_id": [1, 2, 3],
            "website_session_id": [20, 104, 152],
            "price_usd": [49.99, 49.99, 59.99],
        }
    ).to_csv(folder / "orders.csv", index=False)
    pd.DataFrame(
        {
            "product_id": [1, 2],
            "product_name": [
                "The Original Mr. Fuzzy",
                "The Forever Love Bear",
            ],
        }
    ).to_csv(folder / "products.csv", index=False)
    return folder


def count_rows(db_path, table):
    connection = sqlite3.connect(db_path)
    n = pd.read_sql(f"SELECT COUNT(*) AS n FROM {table}", connection)[
        "n"
    ].iloc[0]
    connection.close()
    return n


def test_one_table_per_csv(tmp_path):
    raw = make_raw_dir(tmp_path / "raw")
    tables = build_database(raw, tmp_path / "test.db")
    assert tables == ["orders", "products"]


def test_tables_keep_all_rows(tmp_path):
    raw = make_raw_dir(tmp_path / "raw")
    db = tmp_path / "test.db"
    build_database(raw, db)
    assert count_rows(db, "orders") == 3
    assert count_rows(db, "products") == 2


def test_running_twice_does_not_duplicate_rows(tmp_path):
    raw = make_raw_dir(tmp_path / "raw")
    db = tmp_path / "test.db"
    build_database(raw, db)
    build_database(raw, db)
    assert count_rows(db, "orders") == 3


def test_database_folder_is_created(tmp_path):
    raw = make_raw_dir(tmp_path / "raw")
    db = tmp_path / "new_folder" / "test.db"
    build_database(raw, db)
    assert db.exists()


def test_empty_folder_raises_error(tmp_path):
    empty = tmp_path / "empty"
    empty.mkdir()
    with pytest.raises(FileNotFoundError):
        build_database(empty, tmp_path / "test.db")
