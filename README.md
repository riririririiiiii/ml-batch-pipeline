# Practical Task 7: Batch Prediction Pipeline

Simulation of a real-world batch ML system: **database -> model -> predictions -> schedule**.
Dataset and model come from Practical Task 6 (heart failure clinical records, `DEATH_EVENT`).

## Architecture

```
 input_data (SQLite) --> batch_predict.py --> predictions (SQLite)
        ^                      |
        |                      +-- loads model.joblib
 simulate_new_data.py          ^
 (new rows arrive)             |
                      scheduler.py / cron (every 5 min)
```

## Database (SQLite, `pipeline.db`)

| table | columns |
|---|---|
| `input_data` | `id`, `age`, `anaemia`, `creatinine_phosphokinase`, `diabetes`, `ejection_fraction`, `high_blood_pressure`, `platelets`, `serum_creatinine`, `serum_sodium`, `sex`, `smoking`, `time` |
| `predictions` | `id` (= `input_data.id`), `prediction`, `prediction_timestamp` (UTC) |

Each run predicts only rows that have no prediction yet (`LEFT JOIN ... WHERE p.id IS NULL`). The job is idempotent: re-running it, or running cron and the scheduler at the same time, never creates duplicates (`INSERT OR IGNORE`).

Robustness: rows with missing values are skipped and logged; a missing model or uninitialised DB gives a clear error; the script exits with code 1 on failure (visible to cron); data is processed in chunks of 1000 rows, one transaction per chunk.

## Setup

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   |   Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
# heart_failure_clinical_records_dataset.csv must be in data/
python init_db.py        # create tables + load data
python train_model.py    # creates model.joblib (or use your model from Task 6)
python batch_predict.py  # one manual run
python show_results.py   # check the tables
```

## Scheduling

**Option A: Python scheduler** (runs every 5 minutes, interval set in `config.py`):
```bash
python scheduler.py
```
For a quick demo, run it every 10 seconds:
```
# PowerShell
$env:PIPELINE_INTERVAL=10; python scheduler.py
# Linux / Mac
PIPELINE_INTERVAL=10 python scheduler.py
```

**Option B: cron** (see `crontab.example`):
```
*/5 * * * * cd /path/to/ml-batch-pipeline && /path/to/venv/bin/python batch_predict.py >> batch.log 2>&1
```

## Demo

In a second terminal, add new data while the scheduler runs:
```bash
python simulate_new_data.py 5   # inserts 5 new rows
python show_results.py          # after the next run they have predictions
```

## Files

- `config.py` - paths, feature list, interval (override via env: `PIPELINE_DB`, `PIPELINE_MODEL`, `PIPELINE_CSV`, `PIPELINE_INTERVAL`)
- `db.py` - connection and schema helpers
- `init_db.py` - schema and data loading
- `train_model.py` - model training
- `batch_predict.py` - the batch job
- `scheduler.py` - Python scheduler
- `simulate_new_data.py` - simulates incoming data
- `show_results.py` - quick DB check
- `crontab.example` - cron alternative to the scheduler
