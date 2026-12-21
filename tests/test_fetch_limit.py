import sys
import duckdb
sys.path.insert(0, "src")
from guarded import fetch_capped, DB_PATH, MAX_ROWS

con = duckdb.connect(DB_PATH, read_only=True)

cases = [
    ("SELECT * FROM sales_all", MAX_ROWS, True),
    ("SELECT * FROM sales_all LIMIT 10", 10, False),
    (f"SELECT * FROM sales_all LIMIT {MAX_ROWS}", MAX_ROWS, False),
    (f"SELECT * FROM sales_all LIMIT {MAX_ROWS + 1}", MAX_ROWS, True),
]
for sql, want_n, want_truncated in cases:
    rows, truncated = fetch_capped(con.execute(sql))
    ok = len(rows) == want_n and truncated == want_truncated
    print(("ผ่าน" if ok else "ไม่ผ่าน"), f"ได้ {len(rows)} แถว ถูกตัด={truncated} | {sql}")
con.close()