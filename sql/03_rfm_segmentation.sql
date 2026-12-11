
-- RFM Customer Segmentation
-- Recency reference date: latest transaction date in the dataset.

WITH customer_rfm AS (
    SELECT
        customer_id,
        MAX(invoice_date)::DATE AS last_purchase_date,
        (
            SELECT MAX(invoice_date)::DATE
            FROM retail_transactions
        ) - MAX(invoice_date)::DATE AS recency_days,
        COUNT(DISTINCT invoice_no) AS frequency,
        SUM(quantity * unit_price) AS monetary_value
    FROM retail_transactions
    WHERE customer_id IS NOT NULL
      AND quantity > 0
      AND unit_price > 0
    GROUP BY customer_id
),
rfm_scores AS (
    SELECT
        *,
        NTILE(5) OVER (
            ORDER BY recency_days DESC
        ) AS recency_score,
        NTILE(5) OVER (
            ORDER BY frequency ASC
        ) AS frequency_score,
        NTILE(5) OVER (
            ORDER BY monetary_value ASC
        ) AS monetary_score
    FROM customer_rfm
),
rfm_segments AS (
    SELECT
        *,
        CASE
            WHEN recency_score >= 4
             AND frequency_score >= 4
             AND monetary_score >= 4
                THEN 'Champions'
            WHEN frequency_score >= 4
             AND monetary_score >= 3
                THEN 'Loyal Customers'
            WHEN recency_score >= 4
             AND frequency_score <= 2
                THEN 'Recent Customers'
            WHEN recency_score <= 2
             AND frequency_score >= 3
                THEN 'At Risk'
            WHEN recency_score <= 2
             AND frequency_score <= 2
                THEN 'Hibernating'
            ELSE 'Potential Loyalists'
        END AS customer_segment
    FROM rfm_scores
)
SELECT
    customer_segment,
    COUNT(*) AS customer_count,
    ROUND(SUM(monetary_value), 2) AS total_gross_sales,
    ROUND(AVG(monetary_value), 2) AS avg_customer_spend,
    ROUND(AVG(frequency), 2) AS avg_invoice_frequency,
    ROUND(AVG(recency_days), 1) AS avg_recency_days
FROM rfm_segments
GROUP BY customer_segment
ORDER BY total_gross_sales DESC;
