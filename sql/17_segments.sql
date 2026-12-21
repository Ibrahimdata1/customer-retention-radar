SELECT
  CASE WHEN n_orders < 3 THEN 'new (<3 orders)'
       ELSE 'regular (3+ orders)' END AS segment,
  COUNT(*) AS n_customers,
  COUNT(*) FILTER (WHERE overdue_ratio > 2) AS n_overdue_gt2
FROM customer_metrics
GROUP BY segment;