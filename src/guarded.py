import duckdb
import sqlglot
from sqlglot import exp
import threading
from config import DB_PATH

ALLOWED = {"customer_risk", "customer_metrics", "orders", "sales_all"}
MAX_ROWS = 1000
TIMEOUT_SEC = 5

class QueryTimeout(Exception):
    pass

def make_safe(sql):
    statements = sqlglot.parse(sql, read="duckdb")
    if len(statements) != 1 or statements[0] is None:
        raise ValueError("ต้องมีคำสั่งเดียวเท่านั้น")
    tree = statements[0]
    if not isinstance(tree, exp.Query):
        raise ValueError("อนุญาตเฉพาะ SELECT: " + type(tree).__name__)
    limit = tree.args.get("limit")
    if limit is not None:
        n = limit.expression
        if isinstance(n, exp.Literal) and n.is_int and int(n.name) <= MAX_ROWS:
            return tree.sql(dialect="duckdb")
    return tree.limit(MAX_ROWS + 1).sql(dialect="duckdb")


def check_allowlist(sql, real_names):
    tree = sqlglot.parse_one(sql, read="duckdb")
    cte_names = {c.alias.lower() for c in tree.find_all(exp.CTE)}
    for name in cte_names:
        if name in real_names and name not in ALLOWED:
            raise ValueError("CTE ซ้ำชื่อตารางจริง: " + name)
    for t in tree.find_all(exp.Table):
        if not isinstance(t.this, exp.Identifier) or t.db or t.catalog:
            raise ValueError("ไม่อนุญาต: " + t.sql("duckdb"))
        name = t.name.lower()
        if name not in ALLOWED and name not in cte_names:
            raise ValueError("ไม่อนุญาตตาราง: " + name)

def fetch_capped(result):
    rows = result.fetchmany(MAX_ROWS + 1)
    if len(rows) > MAX_ROWS:
        return rows[:MAX_ROWS], True
    return rows, False


def run_query(sql):
    safe_sql = make_safe(sql)
    con = duckdb.connect(DB_PATH, read_only=True,
                         config={"enable_external_access": False})
    timed_out = threading.Event()

    def on_timeout():
        timed_out.set()
        con.interrupt()

    timer = threading.Timer(TIMEOUT_SEC, on_timeout)
    try:
        real = {r[0].lower() for r in con.execute(
            "SELECT table_name FROM information_schema.tables").fetchall()}
        check_allowlist(safe_sql, real)
        timer.start()
        return fetch_capped(con.execute(safe_sql))
    except duckdb.InterruptException:
        if timed_out.is_set():
            raise QueryTimeout(f"query เกิน {TIMEOUT_SEC} วินาที")
        raise
    finally:
        timer.cancel()
        con.close()