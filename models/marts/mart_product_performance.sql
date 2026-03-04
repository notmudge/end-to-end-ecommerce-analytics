-- Mart: product performance with category rankings

WITH base AS (
    SELECT
        product_id,
        product_name,
        category,
        COUNT(DISTINCT order_id)                AS total_orders,
        SUM(quantity)                           AS units_sold,
        ROUND(SUM(net_revenue),  2)             AS net_revenue,
        ROUND(SUM(gross_profit), 2)             AS gross_profit,
        ROUND(AVG(gross_margin_pct) * 100, 2)  AS avg_margin_pct,
        ROUND(SUM(discount_amount), 2)          AS total_discounts,
        ROUND(AVG(discount_pct) * 100, 2)       AS avg_discount_pct
    FROM intermediate.int_order_items_enriched
    WHERE status = 'completed'
    GROUP BY product_id, product_name, category
),
ranked AS (
    SELECT
        *,
        RANK() OVER (ORDER BY net_revenue DESC)                    AS revenue_rank_overall,
        RANK() OVER (PARTITION BY category ORDER BY net_revenue DESC) AS revenue_rank_in_category,
        ROUND(100.0 * net_revenue / SUM(net_revenue) OVER (), 2)   AS revenue_share_pct,
        ROUND(100.0 * net_revenue / SUM(net_revenue) OVER (PARTITION BY category), 2) AS revenue_share_in_category_pct
    FROM base
)
SELECT * FROM ranked
ORDER BY revenue_rank_overall
