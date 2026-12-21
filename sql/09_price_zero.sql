SELECT
  description,
  COUNT(*) AS n_rows,
  COUNT(*) FILTER (WHERE customer_id IS NOT NULL) AS n_with_customer
FROM raw_sales
WHERE invoice NOT LIKE 'C%'
  AND invoice NOT LIKE 'A%'
  AND quantity > 0
  AND price = 0
GROUP BY description
ORDER BY n_rows DESC
LIMIT 15;