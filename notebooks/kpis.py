"""Main KPIs of the store: revenue, margin, orders and conversion."""

# %% 0. Settings
import sqlite3
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "ecommerce.db"
FIGURES = ROOT / "figures"
FIGURES.mkdir(exist_ok=True)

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

# %% 4. Monthly trend
query = """
SELECT
    strftime('%Y-%m', s.created_at) AS month,
    COUNT(s.website_session_id) AS sessions,
    COUNT(o.order_id) AS orders,
    ROUND(100.0 * COUNT(o.order_id) / COUNT(s.website_session_id), 2) AS conversion_pct
FROM website_sessions AS s
LEFT JOIN orders AS o
    ON s.website_session_id = o.website_session_id
GROUP BY month
ORDER BY month
"""
monthly = pd.read_sql(query, connection)
print(monthly.head())

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 7), sharex=True)

ax1.plot(monthly["month"], monthly["sessions"], marker="o", label="Sessions")
ax1.plot(monthly["month"], monthly["orders"], marker="o", label="Orders")
ax1.set_yscale("log")
ax1.set_ylabel("Count per month (log scale)")
ax1.legend()
ax1.grid(alpha=0.3)

ax2.plot(
    monthly["month"], monthly["conversion_pct"], marker="o", color="tab:green"
)
ax2.set_ylabel("Conversion rate (%)")
ax2.set_xlabel("Month")
ax2.set_xticks(monthly["month"][::6])
ax2.tick_params(axis="x", rotation=45)
ax2.grid(alpha=0.3)

fig.suptitle("Monthly sessions, orders and conversion rate")
fig.tight_layout()
fig.savefig(FIGURES / "monthly_kpis.png", dpi=150)

# %% Close
connection.close()
