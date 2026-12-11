
-- 1. Overall dataset overview
SELECT
    COUNT(*) AS total_transactions,
    COUNT(DISTINCT invoice_no) AS unique_invoices,
    COUNT(DISTINCT stock_code) AS unique_products,
    COUNT(DISTINCT customer_id) AS unique_customers,
    COUNT(DISTINCT country) AS countries
FROM retail_transactions;


-- 2. Monthly sales performance
SELECT
    DATE_TRUNC('month', invoice_date)::DATE AS sales_month,
    SUM(quantity * unit_price) FILTER (
        WHERE quantity > 0 AND unit_price > 0
    ) AS gross_sales,
    COUNT(DISTINCT invoice_no) FILTER (
        WHERE quantity > 0 AND unit_price > 0
    ) AS sales_invoices,
    SUM(quantity) FILTER (
        WHERE quantity > 0 AND unit_price > 0
    ) AS units_sold
FROM retail_transactions
GROUP BY DATE_TRUNC('month', invoice_date)
ORDER BY sales_month;


-- 3. Top 10 products by gross sales
SELECT
    stock_code,
    MAX(description) AS product_description,
    SUM(quantity * unit_price) AS gross_sales,
    SUM(quantity) AS units_sold
FROM retail_transactions
WHERE quantity > 0
  AND unit_price > 0
GROUP BY stock_code
ORDER BY gross_sales DESC
LIMIT 10;


-- 4. Top 10 countries by gross sales
SELECT
    country,
    SUM(quantity * unit_price) AS gross_sales,
    COUNT(DISTINCT invoice_no) AS sales_invoices
FROM retail_transactions
WHERE quantity > 0
  AND unit_price > 0
GROUP BY country
ORDER BY gross_sales DESC
LIMIT 10;
