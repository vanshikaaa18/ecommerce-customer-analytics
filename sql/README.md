# SQL analysis guide

Run `python src/load_sqlite.py` after cleaning. It creates `data/processed/ecommerce_analytics.db` with:

- `transactions`: one cleaned sales line per record, with revenue, calendar, category, region, and profit-proxy fields.
- `customer_rfm`: one record per identified customer with recency, frequency, monetary value, scores, and segment.

`01_analysis_queries.sql` contains 25 interview-level queries in progressive order. Each query has a comment stating the business question and uses only SQLite-compatible syntax. Query 14 onward demonstrates joining the transaction and customer views; queries 16–25 demonstrate running totals, ranking, lag, and `NTILE` window functions.
