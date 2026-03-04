-- Staging: customers
-- Cast types, normalise nulls, add loaded_at audit column.

SELECT
    customer_id,
    TRIM(first_name)                        AS first_name,
    TRIM(last_name)                         AS last_name,
    TRIM(first_name) || ' ' || TRIM(last_name) AS full_name,
    LOWER(TRIM(email))                      AS email,
    region,
    segment,
    channel,
    CAST(signup_date AS DATE)               AS signup_date,
    CAST(is_active AS BOOLEAN)              AS is_active,
    CURRENT_TIMESTAMP                       AS _loaded_at
FROM raw.customers
WHERE customer_id IS NOT NULL
