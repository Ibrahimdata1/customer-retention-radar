SELECT
  customer_id,
  n_orders,
  median_gap,
  days_since_last,
  ROUND(overdue_ratio, 1) AS overdue_ratio,
  ROUND(total_value
        / GREATEST(date_diff('day', first_order_date, last_order_date), 90)
        * 90, 0) AS value_at_risk_90d
FROM customer_metrics_asof(DATE '2011-12-09')
WHERE n_orders >= 3
  AND overdue_ratio > 3
  AND days_since_last <= 180
ORDER BY value_at_risk_90d DESC
LIMIT 10;