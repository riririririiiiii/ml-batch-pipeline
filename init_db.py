"""Create tables input_data and predictions and load the CSV into input_data."""
import sys

import pandas as pd

from config import CSV_PATH, FEATURES
from db import connect, create_schema


def main() -> int:
    if not CSV_PATH.exists():
        print(f"ERROR: dataset not found: {CSV_PATH}", file=sys.stderr)
        return 1
    df = pd.read_csv(CSV_PATH)
    missing = [c for c in FEATURES if c not in df.columns]
    if missing:
        print(f"ERROR: CSV is missing columns: {missing}", file=sys.stderr)
        return 1

    with connect() as conn:
        create_schema(conn)
        n = conn.execute("SELECT COUNT(*) FROM input_data").fetchone()[0]
        if n:
            print(f"input_data already has {n} rows, skipping load")
            return 0
        df[FEATURES].to_sql("input_data", conn, if_exists="append", index=False)
        print(f"Loaded {len(df)} rows into input_data")
    return 0


if __name__ == "__main__":
    sys.exit(main())
