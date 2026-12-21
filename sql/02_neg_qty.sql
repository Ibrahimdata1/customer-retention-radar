SELECT
  invoice LIKE 'C%' AS is_cancel,
  quantity < 0 AS is_neg_qty,
  COUNT(*) AS n_rows
FROM raw_sales
GROUP BY is_cancel, is_neg_qty
ORDER BY is_cancel, is_neg_qty;