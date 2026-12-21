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
from guarded import MAX_ROWS

# (SQL, คาดว่าจะ error ไหม, จำนวนแถวที่คาด, ธง truncated ที่คาด)
CASES = [
    ("SELECT COUNT(*) FROM customer_risk", False, 1, False),
    ("SELECT * FROM sales_all", False, 1000, True),
    ("DROP TABLE raw_sales", True, None, None),
    ("SELECT no_such_col FROM sales_all", True, None, None),
]


async def main(log_file):
    params = StdioServerParameters(
        command=sys.executable,
        args=[SERVER],
        cwd=tempfile.gettempdir(),
        env={"RADAR_LOG_PATH": str(log_file)},

    )
    async with Client(stdio_client(params)) as client:
        tools = await client.list_tools()
        names = [t.name for t in tools.tools]
        print(("ผ่าน" if set(names) == {"query","describe_data"} else "ไม่ผ่าน"), "เครื่องมือที่ server มี:", names)

        for sql, want_error, want_n, want_truncated in CASES:
            result = await client.call_tool("query", {"sql": sql})
            data = json.loads(result.content[0].text)
            if want_error:
                ok = "error" in data and str(MAX_ROWS + 1) not in data["error"]
                detail = data.get("error", "ไม่มี error")[:60]
            else:
                ok = len(data["rows"]) == want_n and data["truncated"] == want_truncated
                detail = f"{len(data['rows'])} แถว ถูกตัด={data['truncated']}"
            print(("ผ่าน" if ok else "ไม่ผ่าน"), detail, "|", sql)
        result = await client.call_tool("describe_data", {})
        data = json.loads(result.content[0].text)
        views = sorted(data["views"])
        ok = views == ["customer_metrics", "customer_risk", "orders", "sales_all"] and "2011-12-09" in data["notes"]
        print(("ผ่าน" if ok else "ไม่ผ่าน"), f"describe_data ส่งคู่มือ {len(views)} view", views)


with tempfile.TemporaryDirectory() as tmp:
    asyncio.run(main(Path(tmp) / "queries.jsonl"))