import sys
import duckdb
from config import DB_PATH

con = duckdb.connect(DB_PATH)
sql_text = open(sys.argv[1]).read()
for statement in sql_text.split(";"):
    if statement.strip():
        con.execute(statement)
con.close()
print("สร้าง view เสร็จ")
