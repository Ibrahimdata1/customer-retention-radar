SELECT
  (SELECT COUNT(*) FROM raw_sales) AS raw_rows,
  (SELECT COUNT(*) FROM sales_all) AS sales_all_rows,
  (SELECT COUNT(*) FROM sales_customers) AS sales_customers_rows,
  (SELECT COUNT(DISTINCT customer_id) FROM sales_customers) AS n_customers;

CREATE OR REPLACE VIEW orders AS
SELECT
  customer_id,
  invoice,
  CAST(MIN(invoice_date) AS DATE) AS order_date,
  SUM(line_total) AS order_value
FROM sales_customers
GROUP BY customer_id, invoice;