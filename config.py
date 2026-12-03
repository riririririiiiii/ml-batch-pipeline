import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

DB_PATH = Path(os.getenv("PIPELINE_DB", BASE_DIR / "pipeline.db"))
MODEL_PATH = Path(os.getenv("PIPELINE_MODEL", BASE_DIR / "model.joblib"))
CSV_PATH = Path(
    os.getenv("PIPELINE_CSV", BASE_DIR / "data" / "heart_failure_clinical_records_dataset.csv")
)

FEATURES = [
    "age", "anaemia", "creatinine_phosphokinase", "diabetes",
    "ejection_fraction", "high_blood_pressure", "platelets",
    "serum_creatinine", "serum_sodium", "sex", "smoking", "time",
]
TARGET = "DEATH_EVENT"

INTERVAL_SECONDS = int(os.getenv("PIPELINE_INTERVAL", 300))  
CHUNK_SIZE = 1000  
