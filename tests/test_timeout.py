import sys, time
import duckdb
sys.path.insert(0, "src")
from guarded import run_query, QueryTimeout, TIMEOUT_SEC, DB_PATH

SLOW = "SELECT SUM(HASH(a.quantity * b.quantity)) FROM sales_all a, sales_all b"
FAST = "SELECT COUNT(*) FROM customer_risk"

con = duckdb.connect(DB_PATH, read_only=True)
expected = con.execute(FAST).fetchall()
con.close()

# ----- ทดสอบข้อ 1: SLOW ต้องถูกตัด -----
start = time.time()
try:
    run_query(SLOW)
    print("ผิด: query ช้าไม่ถูกตัด")
except QueryTimeout as e:
    used = time.time() - start
    ok = TIMEOUT_SEC <= used < TIMEOUT_SEC + 1.5
    print(("ผ่าน" if ok else "ไม่ผ่าน"), f"ตัดที่ {used:.2f} วิ (ตั้งไว้ {TIMEOUT_SEC})")

# ----- ทดสอบข้อ 2: FAST (รันหลัง SLOW ถูกตัดแล้ว) -----
start = time.time()
rows = run_query(FAST)[0]
used = time.time() - start
print(("ผ่าน" if used < TIMEOUT_SEC / 2 and rows == expected else "ไม่ผ่าน"),
      f"query เร็วหลังถูกตัดเสร็จใน {used:.3f} วิ ได้ {rows}")