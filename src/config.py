from pathlib import Path
import os

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = str(ROOT / "data" / "retail.duckdb")
LOG_PATH = Path(os.environ.get("RADAR_LOG_PATH", ROOT / "logs" / "queries.jsonl"))