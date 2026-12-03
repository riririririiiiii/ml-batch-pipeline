"""Simulate new incoming data: insert N rows sampled from the dataset."""
import argparse

import pandas as pd

from config import CSV_PATH, FEATURES
from db import connect


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("n", nargs="?", type=int, default=5, help="rows to insert")
    n = ap.parse_args().n
    rows = pd.read_csv(CSV_PATH)[FEATURES].sample(n, replace=True)
    with connect() as conn:
        rows.to_sql("input_data", conn, if_exists="append", index=False)
    print(f"Inserted {n} new rows into input_data")


if __name__ == "__main__":
    main()
