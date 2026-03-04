-- Staging: orders
-- Cast types, filter invalid records, derive date parts.

SELECT
    order_id,
    customer_id,
    product_id,
    CAST(order_date AS DATE)                AS order_date,
    EXTRACT(YEAR  FROM CAST(order_date AS DATE)) AS order_year,
    EXTRACT(MONTH FROM CAST(order_date AS DATE)) AS order_month,
    EXTRACT(DOW   FROM CAST(order_date AS DATE)) AS order_dow,  -- 0=Sun
    CAST(quantity         AS INTEGER)       AS quantity,
    CAST(unit_price       AS DOUBLE)        AS unit_price,
    CAST(unit_cost        AS DOUBLE)        AS unit_cost,
    CAST(discount_pct     AS DOUBLE)        AS discount_pct,
    CAST(gross_revenue    AS DOUBLE)        AS gross_revenue,
    CAST(discount_amount  AS DOUBLE)        AS discount_amount,
    CAST(net_revenue      AS DOUBLE)        AS net_revenue,
    CAST(cogs             AS DOUBLE)        AS cogs,
    CAST(gross_profit     AS DOUBLE)        AS gross_profit,
    LOWER(TRIM(status))                     AS status,
    CURRENT_TIMESTAMP                       AS _loaded_at
FROM raw.orders
WHERE order_id    IS NOT NULL
  AND customer_id IS NOT NULL
  AND product_id  IS NOT NULL
  AND quantity    > 0
  AND net_revenue >= 0
