SELECT COUNT(*) AS n_regular_overdue
FROM customer_metrics_asof(DATE '2011-12-09')
WHERE n_orders >= 3 AND overdue_ratio > 2;