
-- 1. Top 10 customers by gross sales
SELECT
    customer_id,
    COUNT(DISTINCT invoice_no) AS total_orders,
    SUM(quantity * unit_price) AS gross_sales,
    SUM(quantity) AS total_units_purchased,
    ROUND(
        SUM(quantity * unit_price) /
        NULLIF(COUNT(DISTINCT invoice_no), 0),
        2
    ) AS average_order_value
FROM retail_transactions
WHERE customer_id IS NOT NULL
  AND quantity > 0
  AND unit_price > 0
GROUP BY customer_id
ORDER BY gross_sales DESC
LIMIT 10;


-- 2. Repeat customer analysis
WITH customer_orders AS (
    SELECT
        customer_id,
        COUNT(DISTINCT invoice_no) AS order_count
    FROM retail_transactions
    WHERE customer_id IS NOT NULL
      AND quantity > 0
      AND unit_price > 0
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS total_customers,
    COUNT(*) FILTER (
        WHERE order_count > 1
    ) AS repeat_customers,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE order_count > 1)
        / NULLIF(COUNT(*), 0),
        2
    ) AS repeat_customer_percentage
FROM customer_orders;



-- 3. Customer purchase frequency
WITH customer_orders AS (
    SELECT
        customer_id,
        COUNT(DISTINCT invoice_no) AS order_count,
        SUM(quantity * unit_price) AS gross_sales
    FROM retail_transactions
    WHERE customer_id IS NOT NULL
      AND quantity > 0
      AND unit_price > 0
    GROUP BY customer_id
),
frequency_summary AS (
    SELECT
        CASE
            WHEN order_count = 1 THEN '1 order'
            WHEN order_count BETWEEN 2 AND 5 THEN '2-5 orders'
            WHEN order_count BETWEEN 6 AND 10 THEN '6-10 orders'
            ELSE '11+ orders'
        END AS purchase_frequency,
        COUNT(*) AS customer_count,
        ROUND(SUM(gross_sales), 2) AS gross_sales
    FROM customer_orders
    GROUP BY 1
)
SELECT *
FROM frequency_summary
ORDER BY
    CASE purchase_frequency
        WHEN '1 order' THEN 1
        WHEN '2-5 orders' THEN 2
        WHEN '6-10 orders' THEN 3
        ELSE 4
    END;
