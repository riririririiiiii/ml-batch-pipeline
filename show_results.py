"""Quick look at the database state."""
from db import connect

with connect() as c:
    n_in = c.execute("SELECT COUNT(*) FROM input_data").fetchone()[0]
    n_pr = c.execute("SELECT COUNT(*) FROM predictions").fetchone()[0]
    print(f"input_data rows : {n_in}")
    print(f"predictions rows: {n_pr}  (pending: {n_in - n_pr})")
    print("\nLast 5 predictions (id, prediction, timestamp):")
    for r in c.execute(
        "SELECT id, prediction, prediction_timestamp FROM predictions "
        "ORDER BY id DESC LIMIT 5"
    ):
        print(r)
