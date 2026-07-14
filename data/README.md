# Data guide

## Source and placement

Download the Kaggle Online Retail CSV and save it as `raw/online_retail.csv`.

Expected source columns:

| Column | Meaning | Expected type |
|---|---|---|
| InvoiceNo | Transaction/invoice identifier | string |
| StockCode | Product code | string |
| Description | Product name | string |
| Quantity | Units ordered or returned | integer |
| InvoiceDate | Invoice timestamp | datetime |
| UnitPrice | Unit selling price | decimal |
| CustomerID | Customer identifier | string |
| Country | Customer country | string |

## Cleaning policy

- Keep a raw copy untouched.
- Exclude cancellations (`InvoiceNo` beginning with `C`) and non-positive quantity/price records from sales KPIs; record their volume in the quality report.
- Retain missing `CustomerID` transactions for revenue/product analysis, but exclude them from customer-level metrics and RFM segments.
- Create `revenue`, `order_month`, date parts, a transaction-level `profit_proxy`, and a mapped `region`.
- Use IQR flags for extreme revenue values; preserve valid business transactions by default and document impact rather than silently deleting them.
