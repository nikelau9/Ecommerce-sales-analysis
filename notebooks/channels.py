"""Sessions, orders, conversion and revenue by marketing channel."""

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

# %% 3. Figure: traffic and value of each channel
plot_data = by_channel.sort_values("revenue_per_session")
paid = plot_data["channel"].isin(["gsearch", "bsearch", "socialbook"])
colors = ["tab:blue" if is_paid else "tab:green" for is_paid in paid]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5), sharey=True)

ax1.barh(plot_data["channel"], plot_data["sessions"] / 1000, color=colors)
ax1.set_xlabel("Sessions (thousands)")
ax1.set_title("Traffic")

ax2.barh(plot_data["channel"], plot_data["revenue_per_session"], color=colors)
ax2.set_xlabel("Revenue per session (USD)")
ax2.set_title("Value of each visit")
for y, value in enumerate(plot_data["revenue_per_session"]):
    ax2.text(value + 0.05, y, f"{value:.2f}", va="center")
ax2.set_xlim(0, plot_data["revenue_per_session"].max() * 1.2)

for ax in (ax1, ax2):
    ax.grid(axis="x", alpha=0.3)
    ax.spines[["top", "right"]].set_visible(False)

fig.suptitle(
    "Marketing channels: paid (blue) and free (green), March 2012 – March 2015"
)
fig.tight_layout()
fig.savefig(FIGURES / "channels.png", dpi=150)

# %% Close
connection.close()
