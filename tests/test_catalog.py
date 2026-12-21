import sys

import duckdb

sys.path.insert(0, "src")
from config import DB_PATH
from guarded import ALLOWED
from catalog import CATALOG


def check(ok, text):
    print("ผ่าน" if ok else "ไม่ผ่าน", text)
    return ok


con = duckdb.connect(DB_PATH, read_only=True)
results = []

# 1) รายชื่อ view ในคู่มือ ต้องตรงกับ ALLOWED
results.append(check(set(CATALOG) == ALLOWED,
                     f"view ในคู่มือตรงกับ ALLOWED ({len(CATALOG)} ตัว)"))

# 2) คอลัมน์ในคู่มือ ต้องตรงกับของจริงในฐานข้อมูล
for view in sorted(ALLOWED):
    real = set()
    for row in con.execute(f"DESCRIBE {view}").fetchall():
        real.add(row[0])

    doc = set()
    if view in CATALOG:
        doc = set(CATALOG[view]["columns"])

    missing = sorted(real - doc)
    extra = sorted(doc - real)
    results.append(check(
        real == doc,
        f"{view}: จริง {len(real)} / คู่มือ {len(doc)} | ขาด {missing} เกิน {extra}"))

# 3) ข้อความอธิบายทุกอัน ต้องเป็นข้อความที่ไม่ว่าง
texts = []
for view in CATALOG:
    texts.append(CATALOG[view]["description"])
    for desc in CATALOG[view]["columns"].values():
        texts.append(desc)

all_text_ok = True
for desc in texts:
    if not (isinstance(desc, str) and desc.strip()):
        all_text_ok = False
results.append(check(all_text_ok,
                     f"ข้อความอธิบายทุกอัน ({len(texts)} อัน) เป็นข้อความที่ไม่ว่าง"))

con.close()

if all(results):
    sys.exit(0)
sys.exit(1)