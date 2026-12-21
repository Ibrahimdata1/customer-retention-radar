SELECT
  COUNT(*) AS n_rows,
  COUNT(*) FILTER (WHERE quantity = 0) AS n_qty_zero,
  COUNT(*) FILTER (WHERE price = 0) AS n_price_zero,
  COUNT(*) FILTER (WHERE price < 0) AS n_price_neg,
  COUNT(*) FILTER (WHERE customer_id IS NULL) AS n_no_customer
FROM raw_sales
WHERE invoice NOT LIKE 'C%' AND quantity >= 0;