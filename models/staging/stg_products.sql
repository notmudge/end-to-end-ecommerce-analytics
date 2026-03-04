-- Staging: products
-- Normalise category casing, validate margin.

SELECT
    product_id,
    TRIM(product_name)                      AS product_name,
    INITCAP(TRIM(category))                 AS category,
    CAST(unit_cost  AS DOUBLE)              AS unit_cost,
    CAST(unit_price AS DOUBLE)              AS unit_price,
    ROUND(
        (CAST(unit_price AS DOUBLE) - CAST(unit_cost AS DOUBLE))
        / NULLIF(CAST(unit_price AS DOUBLE), 0), 4
    )                                       AS margin_pct,
    CURRENT_TIMESTAMP                       AS _loaded_at
FROM raw.products
WHERE product_id IS NOT NULL
  AND unit_price > 0
