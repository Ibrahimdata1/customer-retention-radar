import pandas as pd
import duckdb
from config import DB_PATH

FILE = "data/online_retail_II.xlsx"
SHEETS = ["Year 2009-2010", "Year 2010-2011"]

frames = []
for sheet in SHEETS:
    df = pd.read_excel(
        FILE,
        sheet_name=sheet,
        dtype={"Invoice": str, "StockCode": str, "Customer ID": str},
    )
    frames.append(df)

raw = pd.concat(frames, ignore_index=True)

raw.columns = ["invoice", "stock_code", "description", "quantity",
               "invoice_date", "price", "customer_id", "country"]

con = duckdb.connect(DB_PATH)
con.execute("CREATE OR REPLACE TABLE raw_sales AS SELECT * FROM raw")
print(con.execute("SELECT COUNT(*) FROM raw_sales").fetchone())
print(con.execute(
    "SELECT customer_id FROM raw_sales WHERE customer_id IS NOT NULL LIMIT 5"
).fetchall())
con.close()