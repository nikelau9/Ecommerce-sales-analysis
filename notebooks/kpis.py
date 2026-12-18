"""Main KPIs of the store: revenue, margin, orders and conversion."""

# %% 0. Settings
import sqlite3
from pathlib import Path

import pandas as pd

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)

DB = Path(__file__).resolve().parents[1] / "data" / "ecommerce.db"
connection = sqlite3.connect(DB)

# %% 1. Totals of the whole period
query = """
SELECT
    COUNT(*) AS orders,
    ROUND(SUM(price_usd), 2) AS revenue,
    ROUND(SUM(price_usd - cogs_usd), 2) AS margin,
    ROUND(AVG(price_usd), 2) AS average_order_value
FROM orders
"""
totals = pd.read_sql(query, connection)
print(totals)

# %% 2. KPIs by year
query = """
SELECT
    strftime('%Y', created_at) AS year,
    COUNT(*) AS orders,
    ROUND(SUM(price_usd), 2) AS revenue,
    ROUND(SUM(price_usd - cogs_usd), 2) AS margin,
    ROUND(AVG(price_usd), 2) AS average_order_value
FROM orders
GROUP BY year
ORDER BY year
"""
by_year = pd.read_sql(query, connection)
print(by_year)
# %% 3. Conversion rate by year
query = """
SELECT
    strftime('%Y', s.created_at) AS year,
    COUNT(s.website_session_id) AS sessions,
    COUNT(o.order_id) AS orders,
    ROUND(100.0 * COUNT(o.order_id) / COUNT(s.website_session_id), 2) AS conversion_pct
FROM website_sessions AS s
LEFT JOIN orders AS o
    ON s.website_session_id = o.website_session_id
GROUP BY year
ORDER BY year
"""
conversion = pd.read_sql(query, connection)
print(conversion)
# %% Close
connection.close()
