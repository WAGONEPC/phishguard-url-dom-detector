"""Pipeline gabungan 8 tahap: Kaggle Malicious URLs + UCI Phishing Websites dengan SMOTE."""

from __future__ import annotations

import json
import re
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from imblearn.over_sampling import SMOTE
from scipy.io import arff
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

KAGGLE_PATH = Path("dataset/malicious_phish.csv")
UCI_PATH = Path("dataset/Training Dataset.arff")
ARTIFACT_DIR = Path("src/models/artifacts")
SHORTENER_RE = re.compile(
    r"(?:^|/)(bit\.ly|tinyurl\.com|goo\.gl|ow\.ly|t\.co|is\.gd|buff\.ly|cutt\.ly|rb\.gy|shorturl\.at)(?:/|$)",
    re.I,
)
IP_RE = re.compile(r"(?:\d{1,3}\.){3}\d{1,3}")

SHARED_FEATURES = [
    "url_panjang",
    "ada_strip",
    "banyak_subdomain",
    "ada_at",
    "ada_ip",
    "shortener",
    "double_slash",
    "ada_https_token",
]


def load_kaggle_features(path: Path = KAGGLE_PATH) -> tuple[pd.DataFrame, pd.DataFrame]:
    df = pd.read_csv(path)
    raw_counts = df["type"].value_counts()

    df = df.dropna(subset=["url", "type"]).drop_duplicates(subset=["url"]).copy()
    urls = df["url"].astype(str)
    # Ekstraksi cepat berbasis vektorisasi string pandas
    hosts = urls.str.replace(r"^https?://", "", regex=True).str.split("/").str[0].str.lower()

    feats = pd.DataFrame({
        "url_panjang": (urls.str.len() >= 54).astype(np.int8),
        "ada_strip": hosts.str.contains("-", regex=False).astype(np.int8),
        "banyak_subdomain": (hosts.str.count(r"\.") >= 2).astype(np.int8),
        "ada_at": urls.str.contains("@", regex=False).astype(np.int8),
        "ada_ip": hosts.str.contains(IP_RE.pattern, regex=True).astype(np.int8),
        "shortener": urls.str.contains(SHORTENER_RE.pattern, regex=True).astype(np.int8),
        "double_slash": urls.str.slice(8).str.contains("//", regex=False).astype(np.int8),
        "ada_https_token": hosts.str.contains("https", regex=False).astype(np.int8),
    })
    feats["label"] = (df["type"].str.lower() != "benign").astype(np.int8).values
    feats["source"] = "kaggle"

    meta = pd.DataFrame({"type": raw_counts.index, "count": raw_counts.values})
    return feats, meta


def load_uci_features(path: Path = UCI_PATH) -> pd.DataFrame:
    raw_data, _ = arff.loadarff(str(path))
    df = pd.DataFrame(raw_data).astype(int)

    feats = pd.DataFrame({
        "url_panjang": (df["URL_Length"] <= 0).astype(np.int8),
        "ada_strip": (df["Prefix_Suffix"] == -1).astype(np.int8),
        "banyak_subdomain": (df["having_Sub_Domain"] <= 0).astype(np.int8),
        "ada_at": (df["having_At_Symbol"] == -1).astype(np.int8),
        "ada_ip": (df["having_IP_Address"] == -1).astype(np.int8),
        "shortener": (df["Shortining_Service"] == -1).astype(np.int8),
        "double_slash": (df["double_slash_redirecting"] == -1).astype(np.int8),
        "ada_https_token": (df["HTTPS_token"] == -1).astype(np.int8),
        "label": (df["Result"] == -1).astype(np.int8),
        "source": "uci",
    })
    return feats


def run_pipeline() -> None:
    sns.set_theme(style="whitegrid")

    print("1. Akuisisi & ekstraksi fitur Kaggle + UCI...")
    kaggle_df, kaggle_dist = load_kaggle_features()
    uci_df = load_uci_features()

    combined = pd.concat([kaggle_df, uci_df], ignore_index=True)
    print(f"   Kaggle (setelah dedup): {len(kaggle_df):,} baris")
    print(f"   UCI ARFF              : {len(uci_df):,} baris")
    print(f"   Total Gabungan        : {len(combined):,} baris")

    # 2. Plot EDA
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.6))
    axes[0].bar(kaggle_dist["type"], kaggle_dist["count"], color=["#2a9d8f", "#e9c46a", "#e76f51", "#264653"])
    axes[0].set_title("Distribusi Kategori Awal (Kaggle malicious_phish.csv)", fontweight="bold")
    axes[0].set_ylabel("Jumlah URL")
    for i, v in enumerate(kaggle_dist["count"]):
        axes[0].text(i, v + 5000, f"{v:,}", ha="center", fontsize=9, fontweight="bold")

    lbl_counts = combined["label"].value_counts().sort_index()
    axes[1].bar(["Aman (0)", "Bahaya (1)"], lbl_counts.values, color=["#2a9d8f", "#e76f51"], width=0.55)
    axes[1].set_title("Distribusi Label Biner Gabungan (Kaggle + UCI)", fontweight="bold")
    axes[1].set_ylabel("Jumlah URL")
    for i, v in enumerate(lbl_counts.values):
        axes[1].text(i, v + 5000, f"{v:,}\n({v/len(combined)*100:.1f}%)", ha="center", fontweight="bold")

    plt.tight_layout()
    plt.savefig("combined_eda.png", bbox_inches="tight", dpi=110)
    plt.close()

    # 3 & 4. Split 80/20 stratified
    X = combined[SHARED_FEATURES]
    y = combined["label"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"2. Split 80/20 -> Train: {len(X_train):,} | Test (murni): {len(X_test):,}")

    # 5. SMOTE hanya pada X_train
    print("3. Menjalankan SMOTE pada X_train...")
    smote = SMOTE(random_state=42)
    X_train_smote, y_train_smote = smote.fit_resample(X_train, y_train)
    before_c = y_train.value_counts().sort_index()
    after_c = pd.Series(y_train_smote).value_counts().sort_index()
    print(f"   Sebelum SMOTE: Aman={before_c[0]:,}, Bahaya={before_c[1]:,}")
    print(f"   Sesudah SMOTE: Aman={after_c[0]:,}, Bahaya={after_c[1]:,}")

    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    axes[0].bar(["Aman (0)", "Bahaya (1)"], before_c.values, color=["#2a9d8f", "#e76f51"], width=0.5)
    axes[0].set_title("Sebelum SMOTE (X_train)", fontweight="bold")
    axes[1].bar(["Aman (0)", "Bahaya (1)"], after_c.values, color=["#2a9d8f", "#e76f51"], width=0.5)
    axes[1].set_title("Sesudah SMOTE (X_train 50:50)", fontweight="bold")
    for ax, vals in zip(axes, [before_c.values, after_c.values]):
        for i, v in enumerate(vals):
            ax.text(i, v + 5000, f"{v:,}", ha="center", fontweight="bold")
    plt.tight_layout()
    plt.savefig("combined_smote.png", bbox_inches="tight", dpi=110)
    plt.close()

    # 6. Training 4 model pada X_train_smote
    models = {
        "Logistic Regression": Pipeline([
            ("scaler", StandardScaler()),
            ("clf", LogisticRegression(max_iter=1000, random_state=42)),
        ]),
        "Decision Tree": DecisionTreeClassifier(random_state=42),
        "Random Forest": RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1),
        "HistGradientBoosting": HistGradientBoostingClassifier(random_state=42),
    }

    print("4. Melatih & mengevaluasi 4 model...")
    summary = []
    cms = {}
    rocs = {}
    best_name, best_f1, best_model = "", -1.0, None

    for name, model in models.items():
        model.fit(X_train_smote, y_train_smote)
        y_pred = model.predict(X_test)
        y_prob = model.predict_proba(X_test)[:, 1]
        cm = confusion_matrix(y_test, y_pred)
        tn, fp, fn, tp = cm.ravel()
        f1 = f1_score(y_test, y_pred)
        auc = roc_auc_score(y_test, y_prob)

        row = {
            "model": name,
            "accuracy": round(float(accuracy_score(y_test, y_pred)), 4),
            "precision": round(float(precision_score(y_test, y_pred)), 4),
            "recall": round(float(recall_score(y_test, y_pred)), 4),
            "f1_score": round(float(f1), 4),
            "roc_auc": round(float(auc), 4),
            "false_positive": int(fp),
            "false_negative": int(fn),
        }
        summary.append(row)
        cms[name] = cm
        rocs[name] = (roc_curve(y_test, y_prob), auc)
        print(f"   - {name:22s}: Acc={row['accuracy']:.4f} | F1={row['f1_score']:.4f} | AUC={row['roc_auc']:.4f} | FP={fp:,} | FN={fn:,}")

        if f1 > best_f1:
            best_f1 = f1
            best_name = name
            best_model = model

    # 7. Plot Confusion Matrix & ROC
    fig, axes = plt.subplots(2, 2, figsize=(11, 8.5))
    for ax, (name, cm) in zip(axes.ravel(), cms.items()):
        sns.heatmap(
            cm, annot=True, fmt=",d", cmap="Blues", cbar=False, ax=ax,
            xticklabels=["Pred: Aman (0)", "Pred: Bahaya (1)"],
            yticklabels=["Aktual: Aman (0)", "Aktual: Bahaya (1)"],
        )
        ax.set_title(name, fontweight="bold")
    plt.suptitle("Confusion Matrix (Dataset Gabungan Kaggle + UCI, Test Murni)", fontweight="bold")
    plt.tight_layout()
    plt.savefig("combined_cm.png", bbox_inches="tight", dpi=110)
    plt.close()

    plt.figure(figsize=(8.5, 5.8))
    for name, ((fpr, tpr, _), auc) in rocs.items():
        plt.plot(fpr, tpr, linewidth=2, label=f"{name} (AUC = {auc:.4f})")
    plt.plot([0, 1], [0, 1], "k--", linewidth=1, label="Random Guess")
    plt.xlabel("False Positive Rate (Alarm Palsu)")
    plt.ylabel("True Positive Rate (Recall)")
    plt.title("Kurva ROC - Dataset Gabungan (Kaggle + UCI + SMOTE)", fontweight="bold")
    plt.legend(loc="lower right")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig("combined_roc.png", bbox_inches="tight", dpi=110)
    plt.close()

    # Simpan artefak
    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {"model": best_model, "features": SHARED_FEATURES, "name": best_name},
        ARTIFACT_DIR / "combined_best_model.joblib",
    )
    (ARTIFACT_DIR / "combined_metrics.json").write_text(
        json.dumps(
            {
                "dataset_rows": {
                    "kaggle_dedup": len(kaggle_df),
                    "uci_arff": len(uci_df),
                    "total_combined": len(combined),
                    "train_before_smote": len(X_train),
                    "train_after_smote": int(len(X_train_smote)),
                    "test_pure": len(X_test),
                },
                "best_model": best_name,
                "results": summary,
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"\nSelesai! Model terbaik: {best_name} (F1={best_f1:.4f})")


if __name__ == "__main__":
    run_pipeline()
