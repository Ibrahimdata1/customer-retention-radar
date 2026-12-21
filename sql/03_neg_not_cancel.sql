SELECT
  description,
  COUNT(*) AS n_rows,
  MIN(price) AS min_price,
  MAX(price) AS max_price,
  COUNT(*) FILTER (WHERE customer_id IS NULL) AS n_no_customer
FROM raw_sales
WHERE invoice NOT LIKE 'C%' AND quantity < 0
GROUP BY description
ORDER BY n_rows DESC
LIMIT 15;