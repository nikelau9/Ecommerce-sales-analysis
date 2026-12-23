# E-commerce sales analysis

Sales, marketing and conversion analysis of an online toy store with Python and SQL.

The data come from **Maven Fuzzy Factory**, a fictional online store that sells teddy bears (Toy Store E-Commerce Database, Maven Analytics, public domain). It covers three years, from 19 March 2012 to 19 March 2015: 472,871 website sessions, 1.19 million pageviews, 32,313 orders and 1,731 refunds.

The analysis answers five business questions:

1. Is the store growing, and why?
2. Which marketing channels bring the most valuable visitors?
3. Where do visitors drop off before buying?
4. Did the new landing page work better than the home page?
5. Which products sell together, and is there any quality problem?

## Key findings

- **Fast growth.** Revenue was $1.94 M over three years, with a 63 % gross margin. Orders grew 6.5 times from 2012 to 2014: sessions grew 3.7 times and the conversion rate 1.7 times (from 4.1 % to 7.2 %, and 8.4 % in early 2015).
- **Dependence on one paid channel.** `gsearch` ads bring 67 % of the traffic, but each organic or direct visit is worth more ($4.53 and $4.37) than a `gsearch` visit ($4.04).
- **The product page loses most buyers.** Only 45 % of the visitors who see a product add it to the cart: the biggest drop in the funnel.
- **The new landing page lowers the bounce rate.** In a controlled test, `/lander-1` reduced the bounce rate from 58.6 % to 53.1 % (p = 0.0002). The increase in conversion (3.2 % to 4.0 %) is not statistically significant.
- **A quality problem in summer 2014.** Refunds of the best-selling product jumped from about 4 % to 13–14 % in August and September 2014, then returned to normal.

## 1. Growth: sessions, orders and conversion

![Monthly sessions, orders and conversion rate](figures/monthly_kpis.png)

| Year | Orders | Revenue (USD) | Average order value (USD) | Conversion |
| --- | --- | --- | --- | --- |
| 2012 | 2,586 | 129,274 | 49.99 | 4.14 % |
| 2013 | 7,447 | 393,248 | 52.81 | 6.60 % |
| 2014 | 16,860 | 1,075,612 | 63.80 | 7.22 % |
| 2015 (to 19 Mar) | 5,420 | 340,376 | 62.80 | 8.44 % |

The data for 2015 stop on 19 March, so the yearly totals are not comparable. Over the same period (1 January to 19 March), 2015 has 5,420 orders against 2,695 in 2014: the store keeps doubling. The average order value rises with each new product launch and with customers buying more than one item. Sales peak every November (Black Friday and Christmas).

## 2. Marketing channels

![Traffic and revenue per session by channel](figures/channels.png)

| Channel | Sessions | Conversion | Revenue per session (USD) |
| --- | --- | --- | --- |
| gsearch (paid) | 316,035 | 6.75 % | 4.04 |
| bsearch (paid) | 62,823 | 7.19 % | 4.28 |
| Organic search (free) | 43,411 | 7.51 % | 4.53 |
| Direct (free) | 39,917 | 7.15 % | 4.37 |
| socialbook (paid) | 10,685 | 3.21 % | 2.08 |

Sessions without a UTM source are split into organic search (they come from a search engine) and direct traffic (no referring website). Revenue per session is the most a channel can cost per click before it loses money on revenue alone.

## 3. Conversion funnel

![Conversion funnel](figures/funnel.png)

| Step | Sessions | Share of previous step |
| --- | --- | --- |
| All sessions | 472,871 | – |
| Product list | 261,231 | 55.2 % |
| Product page | 210,214 | 80.5 % |
| Cart | 94,953 | **45.2 %** |
| Shipping | 64,484 | 67.9 % |
| Billing | 52,058 | 80.7 % |
| Order | 32,313 | 62.1 % |

Each session is flagged with the steps it reached (`MAX(CASE WHEN ...)` per session in SQL). The two largest drops are the landing page (45 % leave before seeing the products) and the product page (55 % do not add the product to the cart).

## 4. Landing page test: `/home` vs `/lander-1`

Over the whole period, `/lander-1` looks worse than `/home` (4.5 % against 7.1 % conversion). But the two pages ran at different times and with different traffic, so that comparison is misleading. Between 19 June and 28 July 2012 the store split the same traffic (`gsearch` nonbrand ads) between both pages at the same time, which is a fair A/B test:

| Landing page | Sessions | Bounce rate | Conversion |
| --- | --- | --- | --- |
| /home | 2,295 | 58.6 % | 3.22 % |
| /lander-1 | 2,350 | 53.1 % | 4.00 % |

A two-proportion z-test shows that the lower bounce rate is real (z = −3.71, p = 0.0002), while the higher conversion could be chance (z = 1.42, p = 0.16). More sessions would be needed to confirm it.

## 5. Products, cross-sell and refunds

| Product | Items sold | Revenue (USD) | Margin | Refunds | Cross-sell |
| --- | --- | --- | --- | --- | --- |
| The Original Mr. Fuzzy | 24,226 | 1,211,058 | 61.0 % | 5.11 % | 24.1 % |
| The Forever Love Bear | 5,796 | 347,702 | 62.5 % | 2.23 % | 18.3 % |
| The Birthday Sugar Panda | 4,985 | 229,260 | 68.5 % | 6.04 % | 33.5 % |
| The Hudson River Mini bear | 5,018 | 150,490 | 68.4 % | 1.28 % | 8.1 % |

Cross-sell is the share of orders of each primary product that include a second product. The Hudson River Mini bear is rarely bought alone (581 orders) but is the most common add-on: it was added 3,126 times to Mr. Fuzzy.

![Mr. Fuzzy monthly refund rate](figures/mr_fuzzy_refunds.png)

The refund rate of Mr. Fuzzy jumped to 13.8 % in August and 13.3 % in September 2014, against a median month of 4.4 %, and fell back to 2.5–3.7 % from October. A short spike like this points to a faulty batch or a supplier change. It cost about 180 extra refunds, close to $9,000.

## Recommendations

1. **Improve the product page.** It loses 55 % of interested visitors: test clearer photos, reviews and delivery information with A/B tests.
2. **Keep `/lander-1` style landing pages and keep testing.** The bounce rate improvement is proven; the conversion effect needs a larger test.
3. **Reduce the dependence on `gsearch`.** Grow `bsearch` and organic search, which bring more valuable visitors, and review `socialbook`, whose visits are worth half as much.
4. **Offer the Mini bear as an add-on in every cart**, especially with The Forever Love Bear, whose cross-sell rate is the lowest.
5. **Monitor the refund rate every month** with an alert, for example when it doubles the median, to catch quality problems in weeks rather than months.

## Limitations

- The data have no marketing costs, so the profit of each channel cannot be calculated: revenue per session is an upper limit for the cost per click.
- March 2015 is incomplete (up to the 19th).
- Except for the landing page test, the comparisons show associations, not causes.
- The store and the data are fictional, created by Maven Analytics for practice.

## How to reproduce

1. Download the **Toy Store E-Commerce Database** from the [Maven Analytics Data Playground](https://mavenanalytics.io/data-playground) and unzip the CSV files into `data/raw/Maven+Fuzzy+Factory/`.
2. Create the environment and install the project:

   ```
   conda create -n ecommerce -c conda-forge python=3.12 pip -y
   conda activate ecommerce
   pip install -e ".[dev]"
   ```

3. Run the scripts in this order:

   ```
   python notebooks/build_database.py   # CSV files -> data/ecommerce.db
   python notebooks/kpis.py
   python notebooks/channels.py
   python notebooks/funnel.py
   python notebooks/landing_pages.py
   python notebooks/products.py
   ```

The data and the database are not stored in this repository (`data/` is ignored by Git).

## Project structure

```
ecommerce-sales-analysis/
├── docs/                 data dictionary
├── figures/              figures used in this README
├── notebooks/            analysis scripts, one per question
├── src/ecommerce/        reusable code (loading the CSV files into SQLite)
└── pyproject.toml        package settings and dependencies
```

## Tools

Python, SQL (SQLite), pandas, matplotlib and scipy.

## Author

Unai Abascal Ruiz — physicist and electronic engineer, MSc in nuclear physics.