SELECT
  CASE WHEN days_since_last <= 90 THEN '1) 0-90 days'
       WHEN days_since_last <= 180 THEN '2) 91-180 days'
       WHEN days_since_last <= 365 THEN '3) 181-365 days'
       ELSE '4) over 365 days' END AS silent_for,
  COUNT(*) AS n_customers
FROM customer_metrics
WHERE n_orders >= 3 AND overdue_ratio > 2
GROUP BY silent_for
ORDER BY silent_for;