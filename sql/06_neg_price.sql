SELECT invoice, stock_code, description, quantity, price, customer_id
FROM raw_sales
WHERE invoice NOT LIKE 'C%' AND price < 0;