"""Sessions, orders, conversion and revenue by marketing channel."""

# %% 0. Settings
import sqlite3
from pathlib import Path

import pandas as pd

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "ecommerce.db"

connection = sqlite3.connect(DB)

# %% 1. Conversion and revenue by traffic source
query = """
SELECT
    s.utm_source AS utm_source,
    COUNT(s.website_session_id) AS sessions,
    COUNT(o.order_id) AS orders,
    ROUND(100.0 * COUNT(o.order_id) / COUNT(s.website_session_id), 2) AS conversion_pct,
    ROUND(SUM(o.price_usd), 2) AS revenue
FROM website_sessions AS s
LEFT JOIN orders AS o
    ON s.website_session_id = o.website_session_id
GROUP BY utm_source
ORDER BY orders DESC
"""
by_source = pd.read_sql(query, connection)
print(by_source)
# %% 2. Channels: paid sources, organic search and direct traffic
query = """
SELECT
    CASE
        WHEN s.utm_source IS NOT NULL THEN s.utm_source
        WHEN s.http_referer IS NOT NULL THEN 'organic_search'
        ELSE 'direct'
    END AS channel,
    COUNT(s.website_session_id) AS sessions,
    COUNT(o.order_id) AS orders,
    ROUND(100.0 * COUNT(o.order_id) / COUNT(s.website_session_id), 2) AS conversion_pct,
    ROUND(SUM(o.price_usd), 2) AS revenue,
    ROUND(1.0 * SUM(o.price_usd) / COUNT(s.website_session_id), 2) AS revenue_per_session
FROM website_sessions AS s
LEFT JOIN orders AS o
    ON s.website_session_id = o.website_session_id
GROUP BY channel
ORDER BY sessions DESC
"""
by_channel = pd.read_sql(query, connection)
print(by_channel)
# %% Close
connection.close()
