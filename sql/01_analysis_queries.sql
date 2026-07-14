-- E-Commerce Customer Behavior Analytics | SQLite 3.25+
-- Run src/load_sqlite.py first. All queries use valid, cleaned sale transactions.

-- 01 Beginner | Overall KPIs: a baseline for dashboard validation.
SELECT ROUND(SUM(revenue), 2) AS revenue, COUNT(DISTINCT InvoiceNo) AS orders,
       COUNT(DISTINCT CustomerID) AS identified_customers,
       ROUND(SUM(revenue) / COUNT(DISTINCT InvoiceNo), 2) AS average_order_value
FROM transactions;

-- 02 Beginner | Revenue by country using GROUP BY.
SELECT Country, ROUND(SUM(revenue), 2) AS revenue
FROM transactions GROUP BY Country ORDER BY revenue DESC;

-- 03 Beginner | Monthly revenue trend.
SELECT order_month, ROUND(SUM(revenue), 2) AS revenue
FROM transactions GROUP BY order_month ORDER BY order_month;

-- 04 Beginner | Top 10 products by revenue.
SELECT Description, ROUND(SUM(revenue), 2) AS revenue
FROM transactions GROUP BY Description ORDER BY revenue DESC LIMIT 10;

-- 05 Beginner | Order count by region.
SELECT region, COUNT(DISTINCT InvoiceNo) AS orders
FROM transactions GROUP BY region ORDER BY orders DESC;

-- 06 GROUP BY + HAVING | Products generating at least £10,000.
SELECT Description, ROUND(SUM(revenue), 2) AS revenue
FROM transactions GROUP BY Description HAVING SUM(revenue) >= 10000 ORDER BY revenue DESC;

-- 07 GROUP BY + HAVING | Customers with at least five completed orders.
SELECT CustomerID, COUNT(DISTINCT InvoiceNo) AS orders, ROUND(SUM(revenue), 2) AS revenue
FROM transactions WHERE CustomerID IS NOT NULL GROUP BY CustomerID
HAVING COUNT(DISTINCT InvoiceNo) >= 5 ORDER BY revenue DESC;

-- 08 CASE | Classify sales transaction lines by value.
SELECT CASE WHEN revenue < 20 THEN 'Low value' WHEN revenue < 100 THEN 'Medium value'
            ELSE 'High value' END AS value_band,
       COUNT(*) AS lines, ROUND(SUM(revenue), 2) AS revenue
FROM transactions GROUP BY value_band ORDER BY revenue DESC;

-- 09 CASE | Compare UK and international revenue.
SELECT CASE WHEN Country = 'United Kingdom' THEN 'United Kingdom' ELSE 'International' END AS market,
       ROUND(SUM(revenue), 2) AS revenue, COUNT(DISTINCT InvoiceNo) AS orders
FROM transactions GROUP BY market;

-- 10 Subquery | Customers spending above the average customer spend.
SELECT CustomerID, ROUND(SUM(revenue), 2) AS customer_revenue
FROM transactions WHERE CustomerID IS NOT NULL GROUP BY CustomerID
HAVING SUM(revenue) > (
  SELECT AVG(customer_revenue) FROM (
    SELECT SUM(revenue) AS customer_revenue FROM transactions
    WHERE CustomerID IS NOT NULL GROUP BY CustomerID
  )
) ORDER BY customer_revenue DESC;

-- 11 Subquery | Products whose revenue exceeds their category average product revenue.
SELECT t.category, t.Description, ROUND(SUM(t.revenue), 2) AS product_revenue
FROM transactions t GROUP BY t.category, t.Description
HAVING SUM(t.revenue) > (
  SELECT AVG(product_revenue) FROM (
    SELECT SUM(t2.revenue) AS product_revenue FROM transactions t2
    WHERE t2.category = t.category GROUP BY t2.Description
  )
) ORDER BY t.category, product_revenue DESC;

-- 12 CTE | Monthly revenue and month-over-month change.
WITH monthly AS (
  SELECT order_month, SUM(revenue) AS revenue FROM transactions GROUP BY order_month
)
SELECT order_month, ROUND(revenue, 2) AS revenue,
       ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY order_month)) /
             LAG(revenue) OVER (ORDER BY order_month), 2) AS mom_pct_change
FROM monthly ORDER BY order_month;

-- 13 CTE | Repeat-customer rate.
WITH customer_orders AS (
  SELECT CustomerID, COUNT(DISTINCT InvoiceNo) AS order_count
  FROM transactions WHERE CustomerID IS NOT NULL GROUP BY CustomerID
)
SELECT COUNT(*) AS customers, SUM(order_count >= 2) AS repeat_customers,
       ROUND(100.0 * SUM(order_count >= 2) / COUNT(*), 2) AS repeat_customer_rate_pct
FROM customer_orders;

-- 14 JOIN | Revenue by RFM segment.
SELECT c.segment, COUNT(DISTINCT t.CustomerID) AS customers, ROUND(SUM(t.revenue), 2) AS revenue
FROM transactions t JOIN customer_rfm c ON t.CustomerID = c.CustomerID
GROUP BY c.segment ORDER BY revenue DESC;

-- 15 JOIN | Customer purchase behavior with its RFM attributes.
SELECT t.CustomerID, c.segment, c.recency_days, c.frequency, ROUND(SUM(t.revenue), 2) AS revenue
FROM transactions t JOIN customer_rfm c ON t.CustomerID = c.CustomerID
GROUP BY t.CustomerID, c.segment, c.recency_days, c.frequency ORDER BY revenue DESC LIMIT 25;

-- 16 Window function | Running total of monthly revenue.
WITH monthly AS (SELECT order_month, SUM(revenue) AS revenue FROM transactions GROUP BY order_month)
SELECT order_month, ROUND(revenue, 2) AS revenue,
       ROUND(SUM(revenue) OVER (ORDER BY order_month), 2) AS running_revenue
FROM monthly ORDER BY order_month;

-- 17 Window function | Revenue share by region.
WITH region_sales AS (SELECT region, SUM(revenue) AS revenue FROM transactions GROUP BY region)
SELECT region, ROUND(revenue, 2) AS revenue,
       ROUND(100.0 * revenue / SUM(revenue) OVER (), 2) AS revenue_share_pct
FROM region_sales ORDER BY revenue DESC;

-- 18 Ranking | Rank products within each category.
WITH product_sales AS (
 SELECT category, Description, SUM(revenue) AS revenue FROM transactions GROUP BY category, Description
)
SELECT category, Description, ROUND(revenue, 2) AS revenue,
       DENSE_RANK() OVER (PARTITION BY category ORDER BY revenue DESC) AS category_rank
FROM product_sales ORDER BY category, category_rank;

-- 19 Ranking | Top three customers in each region.
WITH customer_region AS (
 SELECT region, CustomerID, SUM(revenue) AS revenue FROM transactions
 WHERE CustomerID IS NOT NULL GROUP BY region, CustomerID
), ranked AS (
 SELECT *, ROW_NUMBER() OVER (PARTITION BY region ORDER BY revenue DESC) AS rn FROM customer_region
)
SELECT region, CustomerID, ROUND(revenue, 2) AS revenue, rn AS region_rank FROM ranked WHERE rn <= 3;

-- 20 Window function | Compare each month's revenue with annual average.
WITH monthly AS (SELECT order_month, SUM(revenue) AS revenue FROM transactions GROUP BY order_month)
SELECT order_month, ROUND(revenue, 2) AS revenue, ROUND(AVG(revenue) OVER (), 2) AS avg_monthly_revenue,
       ROUND(revenue - AVG(revenue) OVER (), 2) AS variance_to_average
FROM monthly ORDER BY order_month;

-- 21 Advanced CTE | Identify customers who ordered in consecutive months.
WITH customer_months AS (
 SELECT DISTINCT CustomerID, order_month, CAST(strftime('%Y', order_date) AS INTEGER) * 12 + CAST(strftime('%m', order_date) AS INTEGER) AS month_num
 FROM transactions WHERE CustomerID IS NOT NULL
), sequenced AS (
 SELECT *, LAG(month_num) OVER (PARTITION BY CustomerID ORDER BY month_num) AS prior_month FROM customer_months
)
SELECT CustomerID, order_month FROM sequenced WHERE month_num - prior_month = 1;

-- 22 Advanced | Pareto cumulative revenue contribution by product.
WITH product_sales AS (SELECT Description, SUM(revenue) AS revenue FROM transactions GROUP BY Description), ranked AS (
 SELECT Description, revenue, SUM(revenue) OVER (ORDER BY revenue DESC) AS cumulative_revenue, SUM(revenue) OVER () AS total_revenue FROM product_sales
)
SELECT Description, ROUND(revenue, 2) AS revenue, ROUND(100.0 * cumulative_revenue / total_revenue, 2) AS cumulative_revenue_pct
FROM ranked ORDER BY revenue DESC;

-- 23 Advanced | Products purchased by champions but not by at-risk customers.
SELECT DISTINCT t.Description
FROM transactions t JOIN customer_rfm c ON t.CustomerID = c.CustomerID
WHERE c.segment = 'Champions' AND t.Description NOT IN (
 SELECT DISTINCT t2.Description FROM transactions t2 JOIN customer_rfm c2 ON t2.CustomerID = c2.CustomerID WHERE c2.segment = 'At Risk'
)
ORDER BY t.Description;

-- 24 Advanced | Largest invoice in every month, retaining ties.
WITH order_sales AS (
 SELECT order_month, InvoiceNo, SUM(revenue) AS order_revenue FROM transactions GROUP BY order_month, InvoiceNo
), ranked AS (
 SELECT *, RANK() OVER (PARTITION BY order_month ORDER BY order_revenue DESC) AS rnk FROM order_sales
)
SELECT order_month, InvoiceNo, ROUND(order_revenue, 2) AS order_revenue FROM ranked WHERE rnk = 1 ORDER BY order_month;

-- 25 Advanced | Customer lifetime value distribution and percentile-like quartiles.
WITH customer_value AS (
 SELECT CustomerID, SUM(revenue) AS lifetime_revenue FROM transactions WHERE CustomerID IS NOT NULL GROUP BY CustomerID
)
SELECT CustomerID, ROUND(lifetime_revenue, 2) AS lifetime_revenue,
       NTILE(4) OVER (ORDER BY lifetime_revenue) AS clv_quartile
FROM customer_value ORDER BY lifetime_revenue DESC;
