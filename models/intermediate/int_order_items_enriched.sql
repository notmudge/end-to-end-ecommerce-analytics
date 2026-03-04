-- Intermediate: enriched order items
-- Joins orders → customers → products into one wide table for marts.

SELECT
    o.order_id,
    o.order_date,
    o.order_year,
    o.order_month,
    o.order_dow,

    -- Customer
    c.customer_id,
    c.full_name      AS customer_name,
    c.region,
    c.segment,
    c.channel        AS acquisition_channel,
    c.signup_date,
    DATE_DIFF('day', c.signup_date, o.order_date) AS days_since_signup,

    -- Product
    p.product_id,
    p.product_name,
    p.category,

    -- Measures
    o.quantity,
    o.unit_price,
    o.discount_pct,
    o.gross_revenue,
    o.discount_amount,
    o.net_revenue,
    o.cogs,
    o.gross_profit,
    ROUND(o.gross_profit / NULLIF(o.net_revenue, 0), 4) AS gross_margin_pct,

    o.status,
    o._loaded_at
FROM staging.stg_orders o
LEFT JOIN staging.stg_customers c USING (customer_id)
LEFT JOIN staging.stg_products  p USING (product_id)
