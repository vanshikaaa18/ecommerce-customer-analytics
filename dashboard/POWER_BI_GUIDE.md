# Power BI dashboard build guide

## Data model

Load `data/processed/clean_transactions.csv` as **Transactions** and `data/processed/customer_rfm.csv` as **Customer RFM**. Create a many-to-one relationship: `Transactions[CustomerID]` → `Customer RFM[CustomerID]`, single-direction filtering from Customer RFM to Transactions. Add a marked calendar table if expanding the dashboard beyond the source's one-year date range.

## Measures (DAX)

```DAX
Revenue = SUM(Transactions[revenue])
Orders = DISTINCTCOUNT(Transactions[InvoiceNo])
Customers = DISTINCTCOUNT(Transactions[CustomerID])
Profit Proxy = SUM(Transactions[profit_proxy])
Average Order Value = DIVIDE([Revenue], [Orders])
Repeat Customers = CALCULATE(DISTINCTCOUNT('Customer RFM'[CustomerID]), 'Customer RFM'[frequency] >= 2)
Repeat Customer Rate = DIVIDE([Repeat Customers], [Customers])
Revenue Previous Month = CALCULATE([Revenue], DATEADD('Calendar'[Date], -1, MONTH))
Revenue MoM % = DIVIDE([Revenue] - [Revenue Previous Month], [Revenue Previous Month])
```

`Profit Proxy` is a scenario value, not accounting profit. Use a true `SUMX(Transactions, Transactions[revenue] - Transactions[COGS])` once COGS is supplied.

## One-page layout

| Area | Visual | Why it matters |
|---|---|---|
| Top | KPI cards: Revenue, Orders, Customers, Profit Proxy, AOV | Immediate performance snapshot |
| Upper left | Line chart: Revenue by InvoiceDate (month) | Reveals trend and seasonality |
| Upper right | Line/column chart: Profit Proxy by month | Tracks margin scenario beside growth |
| Centre left | Horizontal bar: top 10 Description by Revenue | Supports assortment and stock decisions |
| Centre right | Filled map or bar: Country/Region by Revenue | Identifies geographic concentration |
| Bottom left | Stacked bar: Revenue by RFM segment | Converts customer behavior into action |
| Bottom right | Bar: Category by Revenue | Highlights category performance |

Add slicers for `InvoiceDate`, `Region`, `Country`, `category`, and `segment`. Use a consistent £ format, descriptive titles, and tooltips for Revenue, Orders, and AOV. Save the final `.pbix` as `dashboard/Ecommerce_Customer_Analytics.pbix` locally, then add a PNG export to `screenshots/` for the README.
