"""Skrip pelatihan dan evaluasi model deteksi situs phishing."""

from __future__ import annotations

import json
from pathlib import Path

import joblib
import pandas as pd
from scipy.io import arff
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

DATA_PATH = Path("dataset/Training Dataset.arff")
ARTIFACT_DIR = Path("src/models/artifacts")


def load_dataset(path: Path = DATA_PATH) -> tuple[pd.DataFrame, pd.Series, list[str]]:
    raw_data, _ = arff.loadarff(str(path))
    df = pd.DataFrame(raw_data).astype(int)
    y = (df["Result"] == -1).astype(int)  # 1 = Phishing, 0 = Legitimate
    feature_cols = [c for c in df.columns if c != "Result"]
    return df[feature_cols], y, feature_cols


def build_models() -> dict[str, object]:
    return {
        "Logistic Regression": Pipeline([
            ("scaler", StandardScaler()),
            ("clf", LogisticRegression(max_iter=1000, random_state=42)),
        ]),
        "Decision Tree": DecisionTreeClassifier(random_state=42),
        "Random Forest": RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1),
        "Gradient Boosting": GradientBoostingClassifier(n_estimators=200, random_state=42),
    }


def train_and_evaluate() -> None:
    X, y, feature_cols = load_dataset()
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    models = build_models()
    summary = []
    best_name = ""
    best_f1 = -1.0
    best_model = None

    for name, model in models.items():
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        y_prob = model.predict_proba(X_test)[:, 1]
        tn, fp, fn, tp = confusion_matrix(y_test, y_pred).ravel()
        f1 = f1_score(y_test, y_pred)

        metrics = {
            "model": name,
            "accuracy": round(float(accuracy_score(y_test, y_pred)), 4),
            "precision": round(float(precision_score(y_test, y_pred)), 4),
            "recall": round(float(recall_score(y_test, y_pred)), 4),
            "f1_score": round(float(f1), 4),
            "roc_auc": round(float(roc_auc_score(y_test, y_prob)), 4),
            "false_positive": int(fp),
            "false_negative": int(fn),
        }
        summary.append(metrics)
        if f1 > best_f1:
            best_f1 = f1
            best_name = name
            best_model = model

    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    model_path = ARTIFACT_DIR / "best_model.joblib"
    joblib.dump({"model": best_model, "features": feature_cols, "name": best_name}, model_path)

    metrics_path = ARTIFACT_DIR / "metrics.json"
    metrics_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(f"Model terbaik: {best_name} (F1={best_f1:.4f})")
    print(f"Disimpan ke  : {model_path}")
    print(f"Metrik       : {metrics_path}")


if __name__ == "__main__":
    train_and_evaluate()
