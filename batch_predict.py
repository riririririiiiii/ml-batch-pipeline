"""Batch prediction job: read new rows -> predict -> write to predictions."""
import logging
import sys
from datetime import datetime, timezone

import joblib
import pandas as pd

from config import CHUNK_SIZE, DB_PATH, FEATURES, MODEL_PATH
from db import connect, tables_exist

log = logging.getLogger("batch_predict")

SELECT_NEW = f"""
    SELECT i.id, {", ".join("i." + c for c in FEATURES)}
    FROM input_data i
    LEFT JOIN predictions p ON p.id = i.id
    WHERE p.id IS NULL
    ORDER BY i.id
"""


def run_batch(db_path=DB_PATH, model_path=MODEL_PATH) -> int:
    """Predict every input_data row that has no prediction yet.

    Returns the number of predictions written. Safe to run repeatedly and
    concurrently: already predicted rows are skipped (INSERT OR IGNORE).
    """
    # 1. connect to the database
    conn = connect(db_path)
    try:
        if not tables_exist(conn):
            raise RuntimeError("Tables not found. Run `python init_db.py` first.")

        # 2. read input data (only rows without a prediction)
        df = pd.read_sql_query(SELECT_NEW, conn)
        if df.empty:
            log.info("No new rows to predict")
            return 0

        # rows with missing feature values cannot be scored
        bad = df[FEATURES].isna().any(axis=1)
        if bad.any():
            log.warning("Skipping %d rows with missing values: ids=%s",
                        int(bad.sum()), df.loc[bad, "id"].tolist())
            df = df[~bad]
            if df.empty:
                return 0

        # 3. load the trained model
        if not model_path.exists():
            raise FileNotFoundError(
                f"Model not found: {model_path}. Run `python train_model.py` first."
            )
        model = joblib.load(model_path)

        # 4 + 5. generate predictions and write them, chunk by chunk
        written = 0
        ts = datetime.now(timezone.utc).isoformat(timespec="seconds")
        for start in range(0, len(df), CHUNK_SIZE):
            chunk = df.iloc[start:start + CHUNK_SIZE]
            preds = model.predict(chunk[FEATURES])
            rows = [(int(i), int(p), ts) for i, p in zip(chunk["id"], preds)]
            with conn:  # one transaction per chunk
                cur = conn.executemany(
                    "INSERT OR IGNORE INTO predictions "
                    "(id, prediction, prediction_timestamp) VALUES (?, ?, ?)",
                    rows,
                )
            written += cur.rowcount
        log.info("Wrote %d predictions", written)
        return written
    finally:
        conn.close()


def main() -> int:
    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s [%(levelname)s] %(message)s")
    try:
        run_batch()
    except Exception:
        log.exception("Batch run failed")
        return 1  # non-zero exit code is visible to cron / monitoring
    return 0


if __name__ == "__main__":
    sys.exit(main())
