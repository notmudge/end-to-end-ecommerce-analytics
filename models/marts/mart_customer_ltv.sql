-- Mart: customer lifetime value + RFM signals
-- Foundation for the segmentation notebook.

WITH base AS (
    SELECT
        customer_id,
        customer_name,
        region,
        segment,
        acquisition_channel,
        signup_date,
        COUNT(DISTINCT order_id)                        AS total_orders,
        SUM(quantity)                                   AS total_units,
        ROUND(SUM(net_revenue),  2)                     AS total_revenue,
        ROUND(SUM(gross_profit), 2)                     AS total_profit,
        ROUND(AVG(net_revenue),  2)                     AS avg_order_value,
        MIN(order_date)                                 AS first_order_date,
        MAX(order_date)                                 AS last_order_date,
        DATE_DIFF('day', MIN(order_date), MAX(order_date)) AS customer_lifespan_days
    FROM intermediate.int_order_items_enriched
    WHERE status = 'completed'
    GROUP BY customer_id, customer_name, region, segment, acquisition_channel, signup_date
),
rfm AS (
    SELECT
        *,
        -- Recency: days since last order (lower = better)
        DATE_DIFF('day', last_order_date, CURRENT_DATE) AS recency_days,
        -- Frequency score 1-5
        NTILE(5) OVER (ORDER BY total_orders ASC)       AS frequency_score,
        -- Monetary score 1-5
        NTILE(5) OVER (ORDER BY total_revenue ASC)      AS monetary_score
    FROM base
),
rfm_scored AS (
    SELECT
        *,
        -- Recency score 1-5 (5 = most recent)
        NTILE(5) OVER (ORDER BY recency_days DESC)      AS recency_score,
        ROUND((
            NTILE(5) OVER (ORDER BY recency_days DESC) +
            frequency_score +
            monetary_score
        ) / 3.0, 2)                                     AS rfm_score
    FROM rfm
)
SELECT
    *,
    CASE
        WHEN rfm_score >= 4.5                        THEN 'Champions'
        WHEN rfm_score >= 4.0 AND frequency_score >= 4 THEN 'Loyal Customers'
        WHEN rfm_score >= 3.5 AND recency_score >= 4  THEN 'Potential Loyalists'
        WHEN recency_score = 5 AND frequency_score <= 2 THEN 'New Customers'
        WHEN recency_score >= 4 AND rfm_score < 3    THEN 'Promising'
        WHEN rfm_score >= 3.0 AND recency_score <= 3 THEN 'Needs Attention'
        WHEN recency_score <= 2 AND frequency_score >= 3 THEN 'At Risk'
        WHEN recency_score = 1 AND frequency_score >= 4 THEN 'Cant Lose Them'
        WHEN recency_score <= 2 AND rfm_score < 2    THEN 'Lost'
        ELSE 'Hibernating'
    END                                              AS rfm_segment
FROM rfm_scored
ORDER BY rfm_score DESC
