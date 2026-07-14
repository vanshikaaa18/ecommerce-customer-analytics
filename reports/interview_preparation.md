# 30 interview questions and model answers

1. **What business problem did you solve?** I created a decision framework for understanding revenue drivers, customer behavior, product performance, and geographic concentration.
2. **Why this dataset?** It is transaction-level and contains the fields needed for orders, revenue, products, customers, date trends, and countries.
3. **How did you define revenue?** `Quantity × UnitPrice`, summed only for valid completed sales lines.
4. **Why exclude cancellations?** A cancelled invoice is not completed revenue; including it distorts sales and AOV. I still audit the exclusions.
5. **How did you handle missing customer IDs?** I retained them for sales analysis but excluded them from customer counts, repeat rate, and RFM because identity is unknown.
6. **How did you handle duplicates?** I removed exact duplicate rows, which otherwise double-count sales and units.
7. **How did you treat outliers?** I used an IQR flag on transaction-line revenue and retained flagged records pending business validation because large orders can be legitimate.
8. **What types did you fix?** I converted quantity and price to numeric, invoice dates to datetime, and identifiers to strings to preserve leading zeroes.
9. **What derived fields did you create?** Revenue, profit proxy, month/date parts, region, category, and RFM metrics.
10. **Why is profit a proxy?** The source has no COGS. I clearly label the 30% margin scenario and would replace it with actual costs.
11. **What is AOV?** Total valid revenue divided by distinct completed orders.
12. **What is repeat-customer rate?** Identified customers with at least two orders divided by all identified purchasing customers.
13. **Explain RFM.** Recency measures time since latest purchase, frequency measures distinct orders, and monetary measures customer revenue.
14. **How do you avoid RFM score ties?** I rank values with a deterministic method before quantile bucketing.
15. **What does a Champion segment mean?** Customers who are recent and frequent, typically highly valuable; they deserve retention-focused treatment.
16. **Which visualization answers seasonality?** A monthly revenue line chart, supplemented by monthly active customers and orders.
17. **How did you identify top products?** I aggregated transaction revenue by product description and ranked descending.
18. **What is a concentration risk?** When a small group of countries, products, or customers contributes a large share of revenue.
19. **What SQL uses HAVING?** Filtering aggregated groups, such as products exceeding a revenue threshold.
20. **CTE vs subquery?** A CTE improves readability and reuse within a query; a subquery is useful for a contained calculation. Both are scoped to the statement.
21. **What is a window function?** It calculates across related rows without collapsing them, for example running revenue by month.
22. **ROW_NUMBER vs RANK vs DENSE_RANK?** ROW_NUMBER breaks ties, RANK leaves gaps after ties, and DENSE_RANK does not leave gaps.
23. **How did you calculate MoM growth?** Current monthly revenue minus prior month revenue, divided by prior month revenue using `LAG`.
24. **Why use a join in this project?** Joining transactions to RFM segments lets us compare revenue and orders by customer behavior.
25. **How would you validate the dashboard?** Reconcile KPI totals to SQL, test filters, check date grain, spot-check invoices, and document assumptions.
26. **What is one limitation?** Customer IDs are missing on some sales, so retention metrics underrepresent anonymous buyers.
27. **How would you improve the model?** Add COGS, returns, acquisition channel, discounts, inventory, and web-session data.
28. **How would you measure a win-back campaign?** Randomly assign eligible at-risk customers to test/control and compare incremental repeat orders and margin.
29. **How would you make this production-ready?** Orchestrate loads, add data tests, use a warehouse, enforce a semantic layer, and monitor freshness.
30. **What recommendation would you make first?** First quantify the largest revenue/retention opportunity from the generated report, then run a measured pilot with an owner and success metric.
