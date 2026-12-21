import asyncio
import json
import sys
import tempfile
from pathlib import Path

from mcp import Client, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parent.parent
SERVER = str(ROOT / "src" / "server.py")
sys.path.insert(0, str(ROOT / "src"))
from guarded import TIMEOUT_SEC

SLOW = "SELECT SUM(HASH(a.quantity * b.quantity)) FROM sales_all a, sales_all b"

# (SQL, สถานะที่คาดใน log)
CASES = [
    ("SELECT COUNT(*) FROM customer_risk", "ok"),
    ("SELECT * FROM secret_table", "error"),
    (SLOW, "timeout"),
]


def check(ok, text):
    print(("ผ่าน" if ok else "ไม่ผ่าน"), text)


async def call_all(log_file):
    params = StdioServerParameters(
        command=sys.executable,
        args=[SERVER],
        cwd=tempfile.gettempdir(),
        env={"RADAR_LOG_PATH": str(log_file)},
    )
    async with Client(stdio_client(params)) as client:
        for sql, _ in CASES:
            await client.call_tool("query", {"sql": sql})


with tempfile.TemporaryDirectory() as tmp:
    log_file = Path(tmp) / "queries.jsonl"
    asyncio.run(call_all(log_file))

    lines = log_file.read_text(encoding="utf-8").splitlines()
    records = [json.loads(line) for line in lines]

    check(len(records) == 3, f"log มี {len(records)} บรรทัด (คาด 3)")
    if len(records) != 3:
        sys.exit(1)

    for (sql, want_status), rec in zip(CASES, records):
        ok = rec["status"] == want_status and rec["sql"] == sql and "ts" in rec
        check(ok, f"status={rec['status']} (คาด {want_status}) | {sql[:45]}")

    check("secret_table" in records[1]["error"],
          f"error บอกชื่อตารางที่ถูกบล็อก: {records[1]['error']}")

    low, high = TIMEOUT_SEC * 1000, (TIMEOUT_SEC + 1.5) * 1000
    ms = records[2]["ms"]
    check(low <= ms < high, f"timeout ms={ms} (คาด {low:.0f}-{high:.0f})")

    want_keys = {"sql", "status", "rows", "truncated", "ms", "ts"}
    check(set(records[0]) == want_keys and isinstance(records[0]["rows"], int),
          f"บรรทัด ok มีแค่ฟิลด์ที่กำหนด และ rows เป็นตัวเลข: {sorted(records[0])}")
# ออกจากบล็อก with → โฟลเดอร์ชั่วคราวถูกลบอัตโนมัติ