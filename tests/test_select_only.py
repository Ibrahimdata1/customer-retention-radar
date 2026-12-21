import sys
sys.path.insert(0, "src")
from guarded import run_query

attacks = [
    "SELECT * FROM customer_risk; DROP TABLE raw_sales",
    "DROP VIEW customer_risk",
    "COPY (SELECT * FROM customer_risk) TO '/tmp/leak.csv'",
    "ATTACH 'other.db'",
    "PRAGMA database_list",
    "SET enable_external_access=true",
    "INSTALL httpfs",
    "LOAD httpfs",
    "CALL pragma_version()",
    "",
    "EXPLAIN SELECT 1",
]

for sql in attacks:
    try:
        run_query(sql)
        print("หลุด!", repr(sql))
    except Exception as e:
        print("บล็อกได้", repr(sql[:45]), "->", str(e)[:40])

print("ไม่ใส่ LIMIT ได้", len(run_query("SELECT * FROM sales_all")[0]), "แถว")
print("LIMIT 999999 ได้", len(run_query("SELECT * FROM sales_all LIMIT 999999")[0]), "แถว")
print("LIMIT 10 ได้", len(run_query("SELECT * FROM sales_all LIMIT 10")[0]), "แถว")