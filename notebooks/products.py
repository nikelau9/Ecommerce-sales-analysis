"""Products: sales, margin, refunds and cross-sell."""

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

# %% 1. Sales and margin by product
query = """
SELECT
    p.product_name,
    COUNT(*) AS items,
    ROUND(SUM(i.price_usd), 2) AS revenue,
    ROUND(100.0 * SUM(i.price_usd - i.cogs_usd) / SUM(i.price_usd), 1) AS margin_pct
FROM order_items AS i
JOIN products AS p
    ON i.product_id = p.product_id
GROUP BY p.product_name
ORDER BY revenue DESC
"""
sales = pd.read_sql(query, connection)
print(sales)

# %% 2. Refund rate by product
query = """
SELECT
    p.product_name,
    COUNT(i.order_item_id) AS items,
    COUNT(r.order_item_refund_id) AS refunds,
    ROUND(100.0 * COUNT(r.order_item_refund_id) / COUNT(i.order_item_id), 2) AS refund_pct
FROM order_items AS i
JOIN products AS p
    ON i.product_id = p.product_id
LEFT JOIN order_item_refunds AS r
    ON i.order_item_id = r.order_item_id
GROUP BY p.product_name
ORDER BY refund_pct DESC
"""
refunds = pd.read_sql(query, connection)
print(refunds)

# %% 3. Cross-sell: how often a second product is added to each primary product
query = """
SELECT
    pp.product_name AS primary_product,
    COUNT(DISTINCT p.order_id) AS orders,
    COUNT(s.order_item_id) AS cross_sells,
    ROUND(100.0 * COUNT(s.order_item_id) / COUNT(DISTINCT p.order_id), 1) AS cross_sell_pct
FROM order_items AS p
JOIN products AS pp
    ON p.product_id = pp.product_id
LEFT JOIN order_items AS s
    ON p.order_id = s.order_id AND s.is_primary_item = 0
WHERE p.is_primary_item = 1
GROUP BY pp.product_name
ORDER BY orders DESC
"""
cross_sell = pd.read_sql(query, connection)
print(cross_sell)

# %% 4. Mr. Fuzzy refund rate by month: looking for quality problems
query = """
SELECT
    strftime('%Y-%m', i.created_at) AS month,
    COUNT(i.order_item_id) AS items,
    COUNT(r.order_item_refund_id) AS refunds,
    ROUND(100.0 * COUNT(r.order_item_refund_id) / COUNT(i.order_item_id), 1) AS refund_pct
FROM order_items AS i
LEFT JOIN order_item_refunds AS r
    ON i.order_item_id = r.order_item_id
WHERE i.product_id = 1
GROUP BY month
ORDER BY month
"""
mr_fuzzy = pd.read_sql(query, connection)
print(mr_fuzzy.tail(10))

fig, ax = plt.subplots(figsize=(10, 4))
ax.plot(mr_fuzzy["month"], mr_fuzzy["refund_pct"], marker="o", color="tab:red")
ax.axhline(
    mr_fuzzy["refund_pct"].median(),
    color="gray",
    linestyle="--",
    label="Median",
)
ax.set_xticks(mr_fuzzy["month"][::6])
ax.tick_params(axis="x", rotation=45)
ax.set_ylabel("Items refunded (%)")
ax.set_title("The Original Mr. Fuzzy: monthly refund rate")
ax.legend()
ax.grid(alpha=0.3)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(FIGURES / "mr_fuzzy_refunds.png", dpi=150)

# %% Close
connection.close()
