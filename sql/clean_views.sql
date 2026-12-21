CREATE OR REPLACE VIEW sales_all AS
SELECT *, quantity * price AS line_total
FROM raw_sales
WHERE invoice NOT LIKE 'C%'
  AND invoice NOT LIKE 'A%'
  AND quantity > 0
  AND price > 0;

CREATE OR REPLACE VIEW sales_customers AS
SELECT *
FROM sales_all
WHERE customer_id IS NOT NULL;

CREATE OR REPLACE VIEW orders AS
SELECT
  customer_id,
  CAST(invoice_date AS DATE) AS order_date,
  COUNT(DISTINCT invoice) AS n_invoices,
  SUM(line_total) AS order_value
FROM sales_customers
GROUP BY customer_id, order_date;

CREATE OR REPLACE VIEW order_gaps AS
SELECT
  customer_id,
  order_date,
  order_value,
  date_diff('day',
            LAG(order_date) OVER (PARTITION BY customer_id ORDER BY order_date),
            order_date) AS gap_days
FROM orders;

CREATE OR REPLACE VIEW customer_metrics AS
SELECT
  customer_id,
  COUNT(*) AS n_orders,
  MAX(order_date) AS last_order_date,
  MEDIAN(gap_days) AS median_gap,
  AVG(order_value) AS avg_order_value,
  date_diff('day', MAX(order_date), DATE '2011-12-09') AS days_since_last,
  date_diff('day', MAX(order_date), DATE '2011-12-09') / MEDIAN(gap_days) AS overdue_ratio
FROM order_gaps
GROUP BY customer_id;

CREATE OR REPLACE MACRO customer_metrics_asof(t) AS TABLE
WITH o AS (
  SELECT customer_id, order_date, order_value
  FROM orders
  WHERE order_date <= t
),
g AS (
  SELECT
    customer_id, order_date, order_value,
    date_diff('day',
              LAG(order_date) OVER (PARTITION BY customer_id ORDER BY order_date),
              order_date) AS gap_days
  FROM o
)
SELECT
  customer_id,
  COUNT(*) AS n_orders,
  MAX(order_date) AS last_order_date,
  MEDIAN(gap_days) AS median_gap,
  AVG(order_value) AS avg_order_value,
  SUM(order_value) AS total_value,
  MIN(order_date) AS first_order_date,
  date_diff('day', MAX(order_date), t) AS days_since_last,
  date_diff('day', MAX(order_date), t) / MEDIAN(gap_days) AS overdue_ratio
FROM g
GROUP BY customer_id;

CREATE OR REPLACE MACRO backtest_asof(t) AS TABLE
WITH m AS (
  SELECT * FROM customer_metrics_asof(t) WHERE n_orders >= 3
),
labeled AS (
  SELECT
    m.customer_id,
    (m.overdue_ratio > 2) AS flagged,
    NOT EXISTS (
      SELECT 1 FROM orders o
      WHERE o.customer_id = m.customer_id
        AND o.order_date > t
        AND o.order_date <= t + INTERVAL 90 DAY
    ) AS churned
  FROM m
)
SELECT
  t AS cutoff_date,
  COUNT(*) AS n_customers,
  COUNT(*) FILTER (WHERE churned) AS n_churned,
  COUNT(*) FILTER (WHERE flagged) AS n_flagged,
  COUNT(*) FILTER (WHERE flagged AND churned) AS n_flagged_churned,
  ROUND(AVG(churned::INT), 3) AS base_rate,
  ROUND(COUNT(*) FILTER (WHERE flagged AND churned) * 1.0
        / COUNT(*) FILTER (WHERE flagged), 3) AS precision,
  ROUND(COUNT(*) FILTER (WHERE flagged AND churned) * 1.0
        / COUNT(*) FILTER (WHERE churned), 3) AS recall,
  ROUND((COUNT(*) FILTER (WHERE flagged AND churned) * 1.0
        / COUNT(*) FILTER (WHERE flagged)) / AVG(churned::INT), 2) AS lift
FROM labeled;

CREATE OR REPLACE MACRO backtest_thr(t, thr) AS TABLE
WITH m AS (
  SELECT * FROM customer_metrics_asof(t) WHERE n_orders >= 3
),
labeled AS (
  SELECT
    m.customer_id,
    (m.overdue_ratio > thr) AS flagged,
    NOT EXISTS (
      SELECT 1 FROM orders o
      WHERE o.customer_id = m.customer_id
        AND o.order_date > t
        AND o.order_date <= t + INTERVAL 90 DAY
    ) AS churned
  FROM m
)
SELECT
  thr AS threshold,
  COUNT(*) AS n_customers,
  COUNT(*) FILTER (WHERE flagged) AS n_flagged,
  COUNT(*) FILTER (WHERE flagged AND churned) AS n_flagged_churned,
  ROUND(AVG(churned::INT), 3) AS base_rate,
  ROUND(COUNT(*) FILTER (WHERE flagged AND churned) * 1.0
        / COUNT(*) FILTER (WHERE flagged), 3) AS precision,
  ROUND(COUNT(*) FILTER (WHERE flagged AND churned) * 1.0
        / COUNT(*) FILTER (WHERE churned), 3) AS recall,
  ROUND((COUNT(*) FILTER (WHERE flagged AND churned) * 1.0
        / COUNT(*) FILTER (WHERE flagged)) / AVG(churned::INT), 2) AS lift
FROM labeled;

CREATE OR REPLACE VIEW customer_risk AS
SELECT
  customer_id,
  n_orders,
  median_gap,
  days_since_last,
  ROUND(overdue_ratio, 1) AS overdue_ratio,
  ROUND(total_value
        / GREATEST(date_diff('day', first_order_date, last_order_date), 90)
        * 90, 0) AS value_at_risk_90d
FROM customer_metrics_asof(DATE '2011-12-09')
WHERE n_orders >= 3
  AND overdue_ratio > 3
  AND days_since_last <= 180;