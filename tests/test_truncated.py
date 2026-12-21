import sys
sys.path.insert(0, "src")
from guarded import run_query, MAX_ROWS

cases = [
    ("SELECT * FROM sales_all", MAX_ROWS, True),
    ("SELECT * FROM sales_all LIMIT 999999", MAX_ROWS, True),
    (f"SELECT * FROM sales_all LIMIT {MAX_ROWS}", MAX_ROWS, False),
    ("SELECT * FROM sales_all LIMIT 10", 10, False),
    ("SELECT COUNT(*) FROM customer_risk", 1, False),
]
for sql, want_n, want_truncated in cases:
    rows, truncated = run_query(sql)
    ok = len(rows) == want_n and truncated == want_truncated
    print(("ผ่าน" if ok else "ไม่ผ่าน"), f"ได้ {len(rows)} แถว ถูกตัด={truncated} | {sql}")