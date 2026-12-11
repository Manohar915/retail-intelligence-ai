
CREATE OR REPLACE VIEW customer_rfm_segments AS
WITH customer_rfm AS (
    SELECT
        customer_id,
        MAX(invoice_date)::DATE AS last_purchase_date,
        (
            (SELECT MAX(invoice_date)::DATE FROM retail_transactions)
            - MAX(invoice_date)::DATE
        ) AS recency_days,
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
)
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
FROM rfm_scores;
