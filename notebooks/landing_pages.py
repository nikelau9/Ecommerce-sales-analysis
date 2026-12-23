"""Landing pages: bounce rate and conversion, and the /home vs /lander-1 test."""

# %% 0. Settings
import sqlite3
from pathlib import Path

import pandas as pd

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "ecommerce.db"

connection = sqlite3.connect(DB)

# %% 1. Bounce rate and conversion by landing page (all data)
query = """
WITH first_pages AS (
    SELECT
        website_session_id,
        MIN(website_pageview_id) AS first_pageview_id,
        COUNT(*) AS n_pageviews
    FROM website_pageviews
    GROUP BY website_session_id
),
landings AS (
    SELECT
        f.website_session_id,
        p.pageview_url AS landing_page,
        p.created_at,
        f.n_pageviews
    FROM first_pages AS f
    JOIN website_pageviews AS p
        ON f.first_pageview_id = p.website_pageview_id
)
SELECT
    l.landing_page,
    COUNT(*) AS sessions,
    MIN(l.created_at) AS first_seen,
    MAX(l.created_at) AS last_seen,
    ROUND(100.0 * SUM(CASE WHEN l.n_pageviews = 1 THEN 1 ELSE 0 END) / COUNT(*), 1) AS bounce_pct,
    ROUND(100.0 * COUNT(o.order_id) / COUNT(*), 2) AS conversion_pct
FROM landings AS l
LEFT JOIN orders AS o
    ON l.website_session_id = o.website_session_id
GROUP BY l.landing_page
ORDER BY first_seen
"""
by_landing = pd.read_sql(query, connection)
print(by_landing)

# %% Close
connection.close()
