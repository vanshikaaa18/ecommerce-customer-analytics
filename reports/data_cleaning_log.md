# Data cleaning log

## Results

| Check | Result |
|---|---:|
| Raw rows | 541,909 |
| Exact duplicate rows removed | 5,268 |
| Invalid dates found | 0 |
| Invalid numeric values found | 0 |
| Cancelled/non-positive rows excluded from sales | 11,763 |
| Revenue outliers flagged (retained) | 42,624 |
| Clean sales rows | 524,878 |
| Sales rows without customer ID | 132,186 |

## Why these steps matter

1. **Duplicates:** exact repeats inflate revenue, orders, and product counts, so they are removed.
2. **Data types:** numeric coercion and date parsing make arithmetic and trend analysis reliable; malformed values are audited.
3. **Cancellations and non-positive sales:** they are not completed sales, so excluding them prevents revenue and AOV distortion. They remain quantified in the audit for operational follow-up.
4. **Missing customer IDs:** anonymous sales still contribute to revenue, but cannot validly be assigned to a customer, repeat-rate, or RFM metric.
5. **Outliers:** the IQR rule flags unusually large transaction lines. They are retained because wholesale/bulk orders can be genuine; analysts should compare results with and without the flag before excluding them.
6. **Features:** revenue enables commercial KPIs; calendar features enable trend analysis; region supports geographic rollups; RFM makes customer behavior actionable.
7. **Profit proxy:** the source has no cost of goods. A 30% scenario margin is labeled as a proxy and must be replaced with actual COGS before financial reporting.
