SELECT
  COUNT(*) AS n_orders,
  COUNT(DISTINCT customer_id) AS n_customers,
  MIN(order_date) AS first_date,
  MAX(order_date) AS last_date
FROM orders;