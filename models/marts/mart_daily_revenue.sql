-- Mart: daily revenue time series
-- Used for forecasting notebook and executive dashboards.

SELECT
    order_date,
    order_year,
    order_month,
    order_dow,
    COUNT(DISTINCT order_id)                           AS orders,
    COUNT(DISTINCT customer_id)                        AS unique_customers,
    SUM(quantity)                                      AS units_sold,
    ROUND(SUM(gross_revenue),   2)                     AS gross_revenue,
    ROUND(SUM(discount_amount), 2)                     AS discount_given,
    ROUND(SUM(net_revenue),     2)                     AS net_revenue,
    ROUND(SUM(gross_profit),    2)                     AS gross_profit,
    ROUND(AVG(gross_margin_pct) * 100, 2)              AS avg_margin_pct,
    ROUND(SUM(net_revenue) / NULLIF(COUNT(DISTINCT order_id), 0), 2) AS avg_order_value,

    -- 7-day and 28-day rolling revenue
    ROUND(AVG(SUM(net_revenue)) OVER (
        ORDER BY order_date
        ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
    ), 2)                                              AS revenue_7d_rolling,
    ROUND(AVG(SUM(net_revenue)) OVER (
        ORDER BY order_date
        ROWS BETWEEN 27 PRECEDING AND CURRENT ROW
    ), 2)                                              AS revenue_28d_rolling

FROM intermediate.int_order_items_enriched
WHERE status = 'completed'
GROUP BY order_date, order_year, order_month, order_dow
ORDER BY order_date
