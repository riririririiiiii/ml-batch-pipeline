"""Train and save the model (or drop in your Practical Task 6 model instead)."""
import sys

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from config import CSV_PATH, FEATURES, MODEL_PATH, TARGET


def train(df: pd.DataFrame):
    X, y = df[FEATURES], df[TARGET]
    X_tr, X_te, y_tr, y_te = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    model = make_pipeline(
        StandardScaler(),
        RandomForestClassifier(n_estimators=200, random_state=42),
    )
    model.fit(X_tr, y_tr)
    pred = model.predict(X_te)
    metrics = {"accuracy": accuracy_score(y_te, pred), "f1": f1_score(y_te, pred)}
    return model, metrics


def main() -> int:
    if not CSV_PATH.exists():
        print(f"ERROR: dataset not found: {CSV_PATH}", file=sys.stderr)
        return 1
    model, m = train(pd.read_csv(CSV_PATH))
    print(f"accuracy={m['accuracy']:.3f}  f1={m['f1']:.3f}")
    joblib.dump(model, MODEL_PATH)
    print(f"Saved model to {MODEL_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
