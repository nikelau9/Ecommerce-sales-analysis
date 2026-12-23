"""Conversion funnel: where visitors drop off before buying."""

# %% 0. Settings
import sqlite3
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "ecommerce.db"
FIGURES = ROOT / "figures"
FIGURES.mkdir(exist_ok=True)

connection = sqlite3.connect(DB)

# %% 1. Sessions that reach each step
query = """
WITH session_steps AS (
    SELECT
        website_session_id,
        MAX(CASE WHEN pageview_url = '/products' THEN 1 ELSE 0 END) AS saw_products,
        MAX(CASE WHEN pageview_url LIKE '/the-%' THEN 1 ELSE 0 END) AS saw_product_page,
        MAX(CASE WHEN pageview_url = '/cart' THEN 1 ELSE 0 END) AS saw_cart,
        MAX(CASE WHEN pageview_url = '/shipping' THEN 1 ELSE 0 END) AS saw_shipping,
        MAX(CASE WHEN pageview_url LIKE '/billing%' THEN 1 ELSE 0 END) AS saw_billing,
        MAX(CASE WHEN pageview_url = '/thank-you-for-your-order' THEN 1 ELSE 0 END) AS saw_thank_you
    FROM website_pageviews
    GROUP BY website_session_id
)
SELECT
    COUNT(*) AS sessions,
    SUM(saw_products) AS products,
    SUM(saw_product_page) AS product_page,
    SUM(saw_cart) AS cart,
    SUM(saw_shipping) AS shipping,
    SUM(saw_billing) AS billing,
    SUM(saw_thank_you) AS orders
FROM session_steps
"""
funnel = pd.read_sql(query, connection)
print(funnel)

# %% 2. Rates: share of the previous step and of all sessions
steps = funnel.T.reset_index()
steps.columns = ["step", "sessions"]
steps["pct_of_previous"] = (
    100 * steps["sessions"] / steps["sessions"].shift(1)
).round(1)
steps["pct_of_total"] = (
    100 * steps["sessions"] / steps["sessions"].iloc[0]
).round(1)
print(steps)

# %% 3. Figure
fig, ax = plt.subplots(figsize=(9, 4.5))
bars = ax.barh(steps["step"], steps["sessions"] / 1000, color="tab:blue")
ax.invert_yaxis()
for bar, total, previous in zip(
    bars, steps["pct_of_total"], steps["pct_of_previous"]
):
    label = f"{total:.1f} % of sessions"
    if pd.notna(previous):
        label += f"  ({previous:.0f} % of previous step)"
    ax.text(
        bar.get_width() + 5,
        bar.get_y() + bar.get_height() / 2,
        label,
        va="center",
        fontsize=9,
    )
ax.set_xlim(0, steps["sessions"].max() / 1000 * 1.6)
ax.set_xlabel("Sessions (thousands)")
ax.set_title("Conversion funnel, March 2012 – March 2015")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(FIGURES / "funnel.png", dpi=150)

# %% Close
connection.close()
