SELECT
  COUNT(*) AS rows_total,
  COUNT(*) FILTER (WHERE invoice LIKE 'C%') AS rows_cancel,
  COUNT(*) FILTER (WHERE quantity < 0) AS rows_neg_qty,
  COUNT(*) FILTER (WHERE customer_id IS NULL) AS rows_no_customer
FROM raw_sales;