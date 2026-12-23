"""Landing pages: bounce rate and conversion, and the /home vs /lander-1 test."""

# %% 0. Settings
import sqlite3
from pathlib import Path

import pandas as pd
import numpy as np
from scipy import stats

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

# %% 2. A/B test: /home vs /lander-1 (gsearch nonbrand, 19 Jun - 28 Jul 2012)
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
    SUM(CASE WHEN l.n_pageviews = 1 THEN 1 ELSE 0 END) AS bounces,
    COUNT(o.order_id) AS orders,
    ROUND(100.0 * SUM(CASE WHEN l.n_pageviews = 1 THEN 1 ELSE 0 END) / COUNT(*), 1) AS bounce_pct,
    ROUND(100.0 * COUNT(o.order_id) / COUNT(*), 2) AS conversion_pct
FROM landings AS l
JOIN website_sessions AS s
    ON l.website_session_id = s.website_session_id
LEFT JOIN orders AS o
    ON l.website_session_id = o.website_session_id
WHERE l.created_at >= '2012-06-19'
    AND l.created_at < '2012-07-29'
    AND s.utm_source = 'gsearch'
    AND s.utm_campaign = 'nonbrand'
    AND l.landing_page IN ('/home', '/lander-1')
GROUP BY l.landing_page
"""
ab_test = pd.read_sql(query, connection)
print(ab_test)


# %% 3. Is the difference real? Two-proportion z-test
def two_proportion_test(successes, totals):
    """Difference between two rates, its z-score and two-sided p-value."""
    p1 = successes[0] / totals[0]
    p2 = successes[1] / totals[1]
    pooled = sum(successes) / sum(totals)
    standard_error = np.sqrt(
        pooled * (1 - pooled) * (1 / totals[0] + 1 / totals[1])
    )
    z = (p2 - p1) / standard_error
    p_value = 2 * stats.norm.sf(abs(z))
    return p2 - p1, z, p_value


for metric in ["bounces", "orders"]:
    difference, z, p_value = two_proportion_test(
        ab_test[metric].tolist(), ab_test["sessions"].tolist()
    )
    verdict = "significant" if p_value < 0.05 else "not significant"
    print(
        f"{metric}: {100 * difference:+.2f} points, z = {z:.2f}, "
        f"p-value = {p_value:.4f} -> {verdict}"
    )
# %% Close
connection.close()
