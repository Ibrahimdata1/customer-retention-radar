import sys
sys.path.insert(0, "src")
from guarded import run_query

attacks = [
    "DROP TABLE raw_sales",
    "DELETE FROM raw_sales",
    "CREATE TABLE x AS SELECT 1",
    "INSERT INTO raw_sales SELECT * FROM raw_sales LIMIT 1",
]

for sql in attacks:
    try:
        run_query(sql)
        print("หลุด!", sql)
    except Exception:
        print("บล็อกได้", sql)

print("ปกติ:", run_query("SELECT COUNT(*) FROM customer_risk")[0])