from mcp.server.mcpserver import MCPServer
from guarded import run_query, QueryTimeout, MAX_ROWS
import duckdb
from catalog import CATALOG, DATA_NOTES
import json
from datetime import datetime
from config import LOG_PATH
import time

def write_log(record):
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    record["ts"] = datetime.now().isoformat(timespec="seconds")
    line = json.dumps(record, ensure_ascii=False)
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(line + "\n")

mcp = MCPServer("customer-retention-radar")


@mcp.tool()
def query(sql: str) -> dict:
    """Run ONE read-only DuckDB SELECT on the retail views and return the rows.

    Call describe_data once before writing SQL to see the allowed views and columns.
    Rules:
    - Never calculate, estimate or round numbers yourself. Every number you state
      must come from the rows returned here. This includes averages, ratios,
      differences and totals: if you need one, add it to the SQL as a column and
      run the query again.
    - Always show the SQL you ran and the returned rows as a table, then explain
      the result in the language the user writes in.
    - If truncated is true, say that only the first 1000 rows are shown. Do not
      treat them as the full result. Prefer COUNT, SUM and GROUP BY over listing rows.
    - If the data cannot answer the question, say so plainly and list the data
      that does exist (from describe_data). Do not guess.
    - If the question is ambiguous (for example 'best customers' with no measure,
      or no time frame), ask ONE short question that covers everything missing.
      After the user replies, do not ask again: use a sensible default for anything
      still missing (for the time frame, the whole data period), run the query,
      and state the assumption you made.
    - If the result has an error, read it and fix the SQL once. If a view is not
      allowed, do not try to get around it: tell the user.
    """
    start = time.perf_counter()
    try:
        rows, truncated = run_query(sql)
    except (ValueError, QueryTimeout,duckdb.Error) as e:
        ms = round((time.perf_counter() - start) * 1000)
        status = "timeout" if isinstance(e, QueryTimeout) else "error"
        msg = str(e).replace(f" LIMIT {MAX_ROWS + 1}", "")
        write_log({"sql": sql, "status": status, "error": msg, "ms": ms})
        return {"sql": sql, "error": msg}
    ms = round((time.perf_counter() - start) * 1000)
    write_log({"sql": sql, "status": "ok", "rows": len(rows), "truncated": truncated, "ms": ms})
    return {"sql": sql, "rows": rows, "truncated": truncated} 

@mcp.tool()
def describe_data() -> dict:
    """List the views you may query and describe every column. Call this first, before writing any SQL."""
    return {"notes": DATA_NOTES, "views": CATALOG}

if __name__ == "__main__":
    mcp.run()
    
