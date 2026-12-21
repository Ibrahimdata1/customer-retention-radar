SELECT
  LEFT(invoice, 1) AS prefix,
  COUNT(*) AS n_rows
FROM raw_sales
GROUP BY prefix
ORDER BY prefix;