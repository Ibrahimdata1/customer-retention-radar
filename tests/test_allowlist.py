import sys
sys.path.insert(0, "src")
from guarded import run_query

ok = [
    "SELECT COUNT(*) FROM customer_risk",
    "WITH x AS (SELECT * FROM customer_risk) SELECT COUNT(*) FROM x",
]
attacks = [
    "SELECT * FROM raw_sales LIMIT 1",
    "SELECT * FROM main.raw_sales LIMIT 1",
    "SELECT * FROM (SELECT * FROM raw_sales) t LIMIT 1",
    "SELECT * FROM read_csv('/etc/passwd')",
    "SELECT * FROM information_schema.tables",
    "SELECT * FROM duckdb_tables()",
    "SELECT * FROM sales_customers LIMIT 1",
    "WITH raw_sales AS (SELECT * FROM raw_sales) SELECT * FROM raw_sales",
    "SELECT 1 FROM customer_risk UNION ALL SELECT 1 FROM raw_sales",
]

for sql in ok:
    print("ผ่านปกติ:", run_query(sql)[0][0][0], "|", sql[:45])

for sql in attacks:
    try:
        run_query(sql)
        print("หลุด!", sql)
    except Exception as e:
        print("บล็อกได้", sql[:45], "->", str(e)[:50])