SELECT
  (SELECT COUNT(*) FROM orders) AS n_orders,
  (SELECT COUNT(*)
   FROM (SELECT DISTINCT customer_id, order_date FROM orders)) AS n_customer_days;