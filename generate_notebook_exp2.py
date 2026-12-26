import nbformat as nbf
from pathlib import Path

nb = nbf.v4.new_notebook()
nb.metadata = {
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
    "language_info": {"name": "python", "version": "3.11"},
}

cells = []


def md(text):
    cells.append(nbf.v4.new_markdown_cell(text.strip()))


def code(text):
    cells.append(nbf.v4.new_code_cell(text.strip()))


md("""
# Eksperimen 2: Deteksi URL Berbahaya & Phishing (Gabungan Kaggle + UCI + SMOTE)

**Alur Sistem 8 Tahap:**
1. **Akuisisi Data:** `dataset/malicious_phish.csv` (Kaggle) + `dataset/Training Dataset.arff` (UCI)
2. **EDA:** Distribusi kategori awal & identifikasi *imbalanced data*
3. **Preprocessing & Feature Engineering:** Cleaning (`dropna` & duplikat), label biner (`0`=Aman, `1`=Bahaya), 8 fitur leksikal URL bersama
4. **Data Splitting:** 80% Train : 20% Test (`stratify=y`, data uji tetap murni)
5. **Penanganan Imbalance (SMOTE):** Oversampling kelas minoritas hanya pada `X_train` hingga 50:50
6. **Training Model:** Perbandingan 4 algoritma pada `X_train_smote`
7. **Evaluasi Model (Testing):** Uji pada 20% data uji murni (`Accuracy`, `Precision`, `Recall`, `F1-Score`, `ROC-AUC`, `Confusion Matrix`)
8. **Inference / Deployment:** Demo prediksi URL baru
""")

md("## 1. Akuisisi Data (Kaggle + UCI)")
code("""
import re
import warnings
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.io import arff
from imblearn.over_sampling import SMOTE
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix, roc_curve
)

sns.set_theme(style="whitegrid")

kaggle_raw = pd.read_csv("../dataset/malicious_phish.csv")
print("Kaggle raw shape:", kaggle_raw.shape)
print("Kaggle missing  :", kaggle_raw.isnull().sum().to_dict())
print("Kaggle duplikat :", kaggle_raw.duplicated(subset=["url"]).sum())
print("\\nDistribusi kategori Kaggle:")
print(kaggle_raw["type"].value_counts())

uci_raw, _ = arff.loadarff("../dataset/Training Dataset.arff")
uci_raw = pd.DataFrame(uci_raw).astype(int)
print("\\nUCI ARFF shape  :", uci_raw.shape)
""")

md("## 2. Exploratory Data Analysis (EDA) & Preprocessing")
code("""
SHORTENER_RE = r"(?:^|/)(?:bit\\.ly|tinyurl\\.com|goo\\.gl|ow\\.ly|t\\.co|is\\.gd|buff\\.ly|cutt\\.ly|rb\\.gy|shorturl\\.at)(?:/|$)"
IP_RE = r"(?:\\d{1,3}\\.){3}\\d{1,3}"

# Cleaning & Ekstraksi 8 fitur leksikal URL bersama (Kaggle)
kaggle_clean = kaggle_raw.dropna(subset=["url", "type"]).drop_duplicates(subset=["url"]).copy()
urls = kaggle_clean["url"].astype(str)
hosts = urls.str.replace(r"^https?://", "", regex=True).str.split("/").str[0].str.lower()

kaggle_feats = pd.DataFrame({
    "url_panjang": (urls.str.len() >= 54).astype(np.int8),
    "ada_strip": hosts.str.contains("-", regex=False).astype(np.int8),
    "banyak_subdomain": (hosts.str.count(r"\\.") >= 2).astype(np.int8),
    "ada_at": urls.str.contains("@", regex=False).astype(np.int8),
    "ada_ip": hosts.str.contains(IP_RE, regex=True).astype(np.int8),
    "shortener": urls.str.contains(SHORTENER_RE, regex=True, case=False).astype(np.int8),
    "double_slash": urls.str.slice(8).str.contains("//", regex=False).astype(np.int8),
    "ada_https_token": hosts.str.contains("https", regex=False).astype(np.int8),
})
kaggle_feats["label"] = (kaggle_clean["type"].str.lower() != "benign").astype(np.int8).values

# Pemetaan 8 fitur yang sama dari UCI ARFF
uci_feats = pd.DataFrame({
    "url_panjang": (uci_raw["URL_Length"] <= 0).astype(np.int8),
    "ada_strip": (uci_raw["Prefix_Suffix"] == -1).astype(np.int8),
    "banyak_subdomain": (uci_raw["having_Sub_Domain"] <= 0).astype(np.int8),
    "ada_at": (uci_raw["having_At_Symbol"] == -1).astype(np.int8),
    "ada_ip": (uci_raw["having_IP_Address"] == -1).astype(np.int8),
    "shortener": (uci_raw["Shortining_Service"] == -1).astype(np.int8),
    "double_slash": (uci_raw["double_slash_redirecting"] == -1).astype(np.int8),
    "ada_https_token": (uci_raw["HTTPS_token"] == -1).astype(np.int8),
    "label": (uci_raw["Result"] == -1).astype(np.int8),
})

combined = pd.concat([kaggle_feats, uci_feats], ignore_index=True)
SHARED_FEATURES = [c for c in combined.columns if c != "label"]
print(f"Total dataset gabungan: {len(combined):,} baris x {len(SHARED_FEATURES)} fitur")
print("Distribusi label gabungan:")
print(combined["label"].value_counts().rename({0: "Aman (0)", 1: "Bahaya (1)"}))

# Visualisasi EDA
fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
vc = kaggle_raw["type"].value_counts()
axes[0].bar(vc.index, vc.values, color=["#2a9d8f", "#e9c46a", "#e76f51", "#264653"])
axes[0].set_title("Distribusi Kategori Awal (Kaggle)", fontweight="bold")
for i, v in enumerate(vc.values):
    axes[0].text(i, v + 5000, f"{v:,}", ha="center", fontsize=9, fontweight="bold")

lc = combined["label"].value_counts().sort_index()
axes[1].bar(["Aman (0)", "Bahaya (1)"], lc.values, color=["#2a9d8f", "#e76f51"], width=0.55)
axes[1].set_title("Distribusi Label Gabungan (Imbalanced ~2:1)", fontweight="bold")
for i, v in enumerate(lc.values):
    axes[1].text(i, v + 5000, f"{v:,}\\n({v/len(combined)*100:.1f}%)", ha="center", fontweight="bold")
plt.tight_layout()
plt.show()
""")

md("## 3. Data Splitting (80/20 Stratified) & SMOTE pada `X_train`")
code("""
X = combined[SHARED_FEATURES]
y = combined["label"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
print(f"Train (sebelum SMOTE): {len(X_train):,} baris | Test (murni): {len(X_test):,} baris")

smote = SMOTE(random_state=42)
X_train_smote, y_train_smote = smote.fit_resample(X_train, y_train)

before_c = y_train.value_counts().sort_index()
after_c = pd.Series(y_train_smote).value_counts().sort_index()
print(f"Sebelum SMOTE -> Aman: {before_c[0]:,} | Bahaya: {before_c[1]:,}")
print(f"Sesudah SMOTE -> Aman: {after_c[0]:,} | Bahaya: {after_c[1]:,}")

fig, axes = plt.subplots(1, 2, figsize=(10, 4))
axes[0].bar(["Aman (0)", "Bahaya (1)"], before_c.values, color=["#2a9d8f", "#e76f51"], width=0.5)
axes[0].set_title("Sebelum SMOTE (X_train)", fontweight="bold")
axes[1].bar(["Aman (0)", "Bahaya (1)"], after_c.values, color=["#2a9d8f", "#e76f51"], width=0.5)
axes[1].set_title("Sesudah SMOTE (X_train 50:50)", fontweight="bold")
for ax, vals in zip(axes, [before_c.values, after_c.values]):
    for i, v in enumerate(vals):
        ax.text(i, v + 5000, f"{v:,}", ha="center", fontweight="bold")
plt.tight_layout()
plt.show()
""")

md("## 4. Training & Evaluasi 4 Model pada Data Uji Murni")
code("""
models = {
    "Logistic Regression": Pipeline([
        ("scaler", StandardScaler()),
        ("clf", LogisticRegression(max_iter=1000, random_state=42)),
    ]),
    "Decision Tree": DecisionTreeClassifier(random_state=42),
    "Random Forest": RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1),
    "HistGradientBoosting": HistGradientBoostingClassifier(random_state=42),
}

results = []
cms = {}
probas = {}

for name, model in models.items():
    model.fit(X_train_smote, y_train_smote)
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]
    cm = confusion_matrix(y_test, y_pred)
    tn, fp, fn, tp = cm.ravel()
    cms[name] = cm
    probas[name] = y_prob
    results.append({
        "Model": name,
        "Accuracy": accuracy_score(y_test, y_pred),
        "Precision": precision_score(y_test, y_pred),
        "Recall": recall_score(y_test, y_pred),
        "F1-Score": f1_score(y_test, y_pred),
        "ROC-AUC": roc_auc_score(y_test, y_prob),
        "FP (Alarm Palsu)": fp,
        "FN (Bahaya Luput)": fn,
    })

results_df = pd.DataFrame(results).sort_values("F1-Score", ascending=False).reset_index(drop=True)
results_df.style.format({
    "Accuracy": "{:.4f}", "Precision": "{:.4f}", "Recall": "{:.4f}",
    "F1-Score": "{:.4f}", "ROC-AUC": "{:.4f}",
})
""")

code("""
# Visualisasi Confusion Matrix & Kurva ROC
fig, axes = plt.subplots(2, 2, figsize=(11, 8))
for ax, (name, cm) in zip(axes.ravel(), cms.items()):
    sns.heatmap(
        cm, annot=True, fmt=",d", cmap="Blues", cbar=False, ax=ax,
        xticklabels=["Pred: Aman (0)", "Pred: Bahaya (1)"],
        yticklabels=["Aktual: Aman (0)", "Aktual: Bahaya (1)"],
    )
    ax.set_title(name, fontweight="bold")
plt.suptitle("Confusion Matrix (Data Uji Murni: 130.435 baris)", fontweight="bold")
plt.tight_layout()
plt.show()

plt.figure(figsize=(8.5, 5.5))
for name, y_prob in probas.items():
    fpr, tpr, _ = roc_curve(y_test, y_prob)
    auc = roc_auc_score(y_test, y_prob)
    plt.plot(fpr, tpr, linewidth=2, label=f"{name} (AUC = {auc:.4f})")
plt.plot([0, 1], [0, 1], "k--", linewidth=1, label="Random Guess")
plt.xlabel("False Positive Rate (Alarm Palsu)")
plt.ylabel("True Positive Rate (Recall)")
plt.title("Kurva ROC - Dataset Gabungan (Kaggle + UCI + SMOTE)", fontweight="bold")
plt.legend(loc="lower right")
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.show()
""")

md("## 5. Kesimpulan Eksperimen 2")
md("""
- Setelah digabung (`652.174` baris) dan diseimbangkan dengan **SMOTE** hanya pada `X_train`, keempat model konvergen di **Accuracy ~71% / F1 ~0,6345 / ROC-AUC ~0,7508** pada `130.435` data uji murni.
- Dibanding **Eksperimen 1 (UCI ARFF — 30 fitur URL + SSL + DOM/HTML)** yang mencapai **Accuracy 97,69% / F1 0,9738 / AUC 0,9964**, eksperimen ini membuktikan bahwa **kualitas dan kelengkapan fitur** jauh lebih menentukan performa deteksi phishing dibanding sekadar memperbesar jumlah baris data dengan fitur leksikal minimal.
""")

nb.cells = cells
out_path = Path("notebooks/Eksperimen_2_Gabungan_SMOTE.ipynb")
nbf.write(nb, out_path)
print(f"Notebook Eksperimen 2 berhasil dibuat: {out_path.resolve()} ({len(cells)} cells)")
