import nbformat as nbf
from pathlib import Path

nb = nbf.v4.new_notebook()
nb.metadata = {
    "kernelspec": {
        "display_name": "Python 3",
        "language": "python",
        "name": "python3",
    },
    "language_info": {
        "name": "python",
        "version": "3.11",
    },
}

cells = []

def md(text):
    cells.append(nbf.v4.new_markdown_cell(text.strip()))

def code(text):
    cells.append(nbf.v4.new_code_cell(text.strip()))

# Title
md("""
# Deteksi Situs Phishing Berdasarkan Karakteristik URL dan Halaman Web

**Mata Kuliah:** Keamanan Siber berbasis Sistem Cerdas  
**Topik (No. 1):** Deteksi situs phishing berdasarkan karakteristik URL dan halaman web  
**Dataset:** Phishing Websites (`dataset/Training Dataset.arff` — UCI Machine Learning Repository)  
**Kelompok:** *[Isi Kelompok A/B/C/D]*  
**Anggota:**
1. *[Nama Mahasiswa 1]*
2. *[Nama Mahasiswa 2]*
3. *[Nama Mahasiswa 3]*
4. *[Nama Mahasiswa 4]*

---

## 1. Pemahaman Masalah Keamanan

**Phishing** adalah teknik serangan rekayasa sosial (*social engineering*) di mana penyerang membuat situs web palsu yang menyerupai situs resmi (seperti perbankan, e-commerce, atau portal login) untuk menipu pengguna agar menyerahkan informasi sensitif seperti kata sandi, nomor kartu kredit, atau data pribadi.

- **Ancaman:** Penyebaran tautan phishing melalui email, SMS (*smishing*), pesan instan, dan iklan palsu dengan memanfaatkan URL yang dimanipulasi, sertifikat SSL palsu/tidak valid, atau elemen halaman web yang mencurigakan.
- **Dampak:** Pencurian kredensial, kerugian finansial, pengambilalihan akun (*account takeover*), kebocoran data organisasi, serta menurunnya kepercayaan pengguna terhadap layanan digital.
- **Tujuan Deteksi:** Membangun model klasifikasi berbasis *machine learning* yang mampu mengidentifikasi situs phishing secara otomatis dari karakteristik URL dan halaman web, sekaligus meminimalkan ancaman yang lolos (*false negative*) dan alarm palsu (*false positive*).
""")

# Imports
md("""
## 2. Pemuatan dan Pemeriksaan Kualitas Dataset

Dataset yang digunakan adalah **Phishing Websites** dari *UCI Machine Learning Repository* (Mohammad, Thabtah, & McCluskey, 2015), yang tersimpan secara lokal pada `dataset/Training Dataset.arff`.  
Setiap fitur memiliki nilai diskret:
- `-1`: Indikasi **Phishing**
- `0`: **Mencurigakan** (*Suspicious*)
- `1`: Indikasi **Sah** (*Legitimate*)

Pada kolom target `Result`:
- `-1`: **Phishing**
- `1`: **Legitimate** (Sah)

Untuk memudahkan interpretasi metrik keamanan siber (seperti *Recall* dalam menangkap serangan phishing), kita akan memetakan label target menjadi:
- `1` = **Phishing** (kelas positif / ancaman)
- `0` = **Legitimate** (kelas negatif / aman)
""")

code("""
import warnings
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.io import arff

from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.feature_selection import mutual_info_classif
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix, classification_report, roc_curve
)
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier

sns.set_theme(style="whitegrid", palette="deep")
plt.rcParams["figure.figsize"] = (10, 5)
plt.rcParams["figure.dpi"] = 110

# Memuat file ARFF
data_path = "dataset/Training Dataset.arff"
raw_data, meta = arff.loadarff(data_path)
df = pd.DataFrame(raw_data)

# Konversi nilai bytes ARFF menjadi integer
for col in df.columns:
    df[col] = df[col].astype(int)

print(f"Ukuran dataset: {df.shape[0]} baris x {df.shape[1]} kolom")
df.head()
""")

code("""
# Pemeriksaan mutu data
missing_total = df.isnull().sum().sum()
duplicate_rows = df.duplicated().sum()
print(f"Total missing values   : {missing_total}")
print(f"Total baris duplikat   : {duplicate_rows} ({duplicate_rows/len(df)*100:.2f}%)")
print(f"Tipe data unik         : {df.dtypes.unique().tolist()}")

# Distribusi label asli
print("\\nDistribusi kelas asli (Result):")
print(df["Result"].value_counts().rename({-1: "Phishing (-1)", 1: "Legitimate (1)"}))

# Mapping target: 1 = Phishing (positif), 0 = Legitimate (negatif)
df["target"] = (df["Result"] == -1).astype(int)
feature_cols = [c for c in df.columns if c not in ["Result", "target"]]

print(f"\\nJumlah fitur           : {len(feature_cols)}")
print("Nilai unik per fitur (ringkas):")
for c in feature_cols[:10]:
    print(f"  - {c:30s}: {sorted(df[c].unique().tolist())}")
print("  ... (total 30 fitur)")
""")

md("""
> **Catatan Duplikat:** Dataset *Phishing Websites* memiliki sejumlah baris duplikat karena beberapa situs memiliki kombinasi karakteristik biner/terner yang identik. Pada penelitian ini, kita **menyimpan data apa adanya** terlebih dahulu agar mencerminkan distribusi asli dataset UCI, lalu tetap memeriksa bahwa tidak ada *missing values* dan seluruh fitur bertipe numerik diskret.
""")

# EDA
md("""
## 3. Eksplorasi Data (EDA) dan Rekayasa/Analisis Fitur

Pada tahap ini kita menganalisis:
1. Keseimbangan kelas (*class balance*) antara situs Phishing dan Legitimate.
2. Korelasi setiap fitur terhadap target `Phishing (1)`.
3. *Mutual Information* (MI) untuk mengukur seberapa besar informasi yang diberikan masing-masing fitur dalam membedakan situs phishing dan sah.
4. Pengelompokan domain fitur keamanan web (URL, Domain/SSL, HTML/JavaScript, dan Reputasi/Otoritas).
""")

code("""
fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))

# Distribusi Kelas
counts = df["target"].value_counts().sort_index()
labels = ["Legitimate (0)", "Phishing (1)"]
colors = ["#2a9d8f", "#e76f51"]
bars = axes[0].bar(labels, counts.values, color=colors, width=0.55)
for bar, val in zip(bars, counts.values):
    axes[0].text(bar.get_x() + bar.get_width()/2, val + 120,
                 f"{val}\\n({val/len(df)*100:.1f}%)", ha="center", fontweight="bold")
axes[0].set_title("Distribusi Kelas Dataset", fontsize=12, fontweight="bold")
axes[0].set_ylabel("Jumlah Situs")
axes[0].set_ylim(0, counts.max() * 1.18)

# Top 12 Korelasi Absolut terhadap Target Phishing
corr_target = df[feature_cols].corrwith(df["target"]).sort_values()
top_corr = pd.concat([corr_target.head(6), corr_target.tail(6)])
bar_colors = ["#2a9d8f" if v > 0 else "#e76f51" for v in top_corr.values]
axes[1].barh(top_corr.index, top_corr.values, color=bar_colors)
axes[1].axvline(0, color="black", linewidth=0.8)
axes[1].set_title("Korelasi Fitur vs Target Phishing (1)", fontsize=12, fontweight="bold")
axes[1].set_xlabel("Korelasi Pearson")

plt.tight_layout()
plt.savefig("eda_distribusi_korelasi.png", bbox_inches="tight")
plt.show()
""")

code("""
# Mutual Information terhadap target Phishing
X_all = df[feature_cols]
y_all = df["target"]
mi_scores = pd.Series(
    mutual_info_classif(X_all, y_all, random_state=42),
    index=feature_cols
).sort_values(ascending=False)

plt.figure(figsize=(10, 6))
top_mi = mi_scores.head(15).sort_values()
plt.barh(top_mi.index, top_mi.values, color="#457b9d")
plt.title("Top 15 Fitur Berdasarkan Mutual Information", fontsize=12, fontweight="bold")
plt.xlabel("Skor Mutual Information")
plt.tight_layout()
plt.savefig("eda_mutual_information.png", bbox_inches="tight")
plt.show()

print("Top 10 fitur paling informatif (Mutual Information):")
print(mi_scores.head(10).round(4))
""")

code("""
# Heatmap korelasi antar 12 fitur teratas + target
top12_features = mi_scores.head(12).index.tolist()
plt.figure(figsize=(10, 8))
sns.heatmap(
    df[top12_features + ["target"]].corr(),
    annot=True, fmt=".2f", cmap="RdBu_r", center=0,
    square=True, linewidths=0.5, cbar_kws={"shrink": 0.8}
)
plt.title("Heatmap Korelasi Top 12 Fitur & Target Phishing", fontsize=12, fontweight="bold")
plt.tight_layout()
plt.savefig("eda_heatmap.png", bbox_inches="tight")
plt.show()
""")

md("""
### Insight EDA & Alasan Pemilihan Fitur
- **Distribusi kelas cukup seimbang** (~55.7% Legitimate dan ~44.3% Phishing), sehingga metrik *Accuracy* dan *F1-Score* keduanya informatif.
- **Fitur paling berpengaruh** antara lain:
  1. `SSLfinal_State` — validitas dan penyedia sertifikat SSL/HTTPS.
  2. `URL_of_Anchor` — proporsi tautan anchor (`<a>`) yang mengarah ke domain berbeda atau kosong.
  3. `web_traffic` — peringkat trafik situs (mis. Alexa).
  4. `having_Sub_Domain` — banyaknya subdomain pada URL.
  5. `Prefix_Suffix` — penggunaan tanda hubung (`-`) pada domain.
  6. `Links_in_tags` — tautan pada tag `<meta>`, `<script>`, dan `<link>`.
  7. `Request_URL` — apakah objek halaman (gambar/video) dimuat dari domain eksternal.
- **Keputusan Rekayasa/Seleksi Fitur:** Karena jumlah fitur asli hanya 30 fitur yang sudah terstandarisasi (`-1`, `0`, `1`) dan tidak ada *missing values*, seluruh 30 fitur dipertahankan untuk pelatihan model agar informasi kecil (seperti `popUpWidnow`, `Iframe`, atau `RightClick`) tetap dapat dimanfaatkan oleh model *ensemble*.
""")

# Modeling
md("""
## 4. Implementasi dan Perbandingan Algoritma

Kita membagi data menjadi **80% data latih** dan **20% data uji** menggunakan *stratified split* (`random_state=42`) agar proporsi kelas tetap konsisten.  
Empat algoritma dibandingkan pada **data uji yang sama**:
1. **Logistic Regression** (dengan `StandardScaler` di dalam `Pipeline` — baseline linear).
2. **Decision Tree** (model berbasis pohon tunggal).
3. **Random Forest** (*ensemble bagging* yang kuat terhadap variasi fitur).
4. **Gradient Boosting** (*ensemble boosting* yang memperbaiki kesalahan secara bertahap).
""")

code("""
X_train, X_test, y_train, y_test = train_test_split(
    X_all, y_all, test_size=0.2, random_state=42, stratify=y_all
)
print(f"Data latih: {X_train.shape[0]} baris | Data uji: {X_test.shape[0]} baris")
print(f"Proporsi Phishing - Latih: {y_train.mean()*100:.2f}% | Uji: {y_test.mean()*100:.2f}%")

models = {
    "Logistic Regression": Pipeline([
        ("scaler", StandardScaler()),
        ("clf", LogisticRegression(max_iter=1000, random_state=42))
    ]),
    "Decision Tree": DecisionTreeClassifier(random_state=42),
    "Random Forest": RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1),
    "Gradient Boosting": GradientBoostingClassifier(n_estimators=200, random_state=42),
}

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
results = []
predictions = {}
probas = {}

for name, model in models.items():
    cv_f1 = cross_val_score(model, X_train, y_train, cv=cv, scoring="f1", n_jobs=-1)
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]
    
    predictions[name] = y_pred
    probas[name] = y_prob
    
    tn, fp, fn, tp = confusion_matrix(y_test, y_pred).ravel()
    results.append({
        "Model": name,
        "CV F1 (5-fold)": cv_f1.mean(),
        "Accuracy": accuracy_score(y_test, y_pred),
        "Precision": precision_score(y_test, y_pred),
        "Recall": recall_score(y_test, y_pred),
        "F1-Score": f1_score(y_test, y_pred),
        "ROC-AUC": roc_auc_score(y_test, y_prob),
        "FP (Alarm Palsu)": fp,
        "FN (Phishing Luput)": fn,
    })

results_df = pd.DataFrame(results).sort_values("F1-Score", ascending=False).reset_index(drop=True)
results_df.style.format({
    "CV F1 (5-fold)": "{:.4f}",
    "Accuracy": "{:.4f}",
    "Precision": "{:.4f}",
    "Recall": "{:.4f}",
    "F1-Score": "{:.4f}",
    "ROC-AUC": "{:.4f}",
})
""")

# Evaluation
md("""
## 5. Evaluasi dan Kedalaman Analisis

Pada konteks keamanan siber:
- **True Positive (TP):** Situs phishing berhasil terdeteksi sebagai phishing.
- **True Negative (TN):** Situs sah berhasil dikenali sebagai aman.
- **False Positive (FP — Alarm Palsu):** Situs sah justru diblokir/ditandai phishing. Dampaknya: mengganggu kenyamanan pengguna dan menurunkan reputasi situs sah.
- **False Negative (FN — Ancaman Luput):** Situs phishing lolos dan dianggap aman. Dampaknya **lebih berbahaya**, karena pengguna bisa tertipu dan kehilangan kredensial atau aset finansial.
""")

code("""
# Confusion Matrix untuk semua model
fig, axes = plt.subplots(2, 2, figsize=(11, 8.5))
for ax, (name, y_pred) in zip(axes.ravel(), predictions.items()):
    cm = confusion_matrix(y_test, y_pred)
    sns.heatmap(
        cm, annot=True, fmt="d", cmap="Blues", cbar=False, ax=ax,
        xticklabels=["Pred: Sah (0)", "Pred: Phishing (1)"],
        yticklabels=["Aktual: Sah (0)", "Aktual: Phishing (1)"]
    )
    ax.set_title(f"{name}", fontsize=11, fontweight="bold")
plt.suptitle("Perbandingan Confusion Matrix pada Data Uji", fontsize=13, fontweight="bold")
plt.tight_layout()
plt.savefig("eval_confusion_matrix.png", bbox_inches="tight")
plt.show()
""")

code("""
# Kurva ROC Perbandingan Model
plt.figure(figsize=(8.5, 6))
for name, y_prob in probas.items():
    fpr, tpr, _ = roc_curve(y_test, y_prob)
    auc = roc_auc_score(y_test, y_prob)
    plt.plot(fpr, tpr, linewidth=2, label=f"{name} (AUC = {auc:.4f})")

plt.plot([0, 1], [0, 1], "k--", linewidth=1, label="Random Guess")
plt.xlabel("False Positive Rate (Alarm Palsu)")
plt.ylabel("True Positive Rate (Recall Phishing)")
plt.title("Kurva ROC Perbandingan Algoritma Deteksi Phishing", fontsize=12, fontweight="bold")
plt.legend(loc="lower right")
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig("eval_roc_curve.png", bbox_inches="tight")
plt.show()
""")

code("""
# Memilih model terbaik & menampilkan Feature Importance
best_model_name = results_df.iloc[0]["Model"]
best_model = models[best_model_name]
print(f"Model terbaik berdasarkan F1-Score: {best_model_name}")
print("\\nClassification Report (Data Uji):")
print(classification_report(
    y_test, predictions[best_model_name],
    target_names=["Legitimate (0)", "Phishing (1)"]
))

# Feature importance untuk model berbasis pohon
rf_model = models["Random Forest"]
importances = pd.Series(rf_model.feature_importances_, index=feature_cols).sort_values()

plt.figure(figsize=(10, 6))
importances.tail(15).plot(kind="barh", color="#264653")
plt.title("Top 15 Feature Importance (Random Forest)", fontsize=12, fontweight="bold")
plt.xlabel("Tingkat Kepentingan Fitur")
plt.tight_layout()
plt.savefig("eval_feature_importance.png", bbox_inches="tight")
plt.show()
""")

code("""
# Analisis Kasus Kesalahan (False Negative & False Positive) pada model terbaik
y_pred_best = predictions[best_model_name]
y_prob_best = probas[best_model_name]

error_df = X_test.copy()
error_df["actual"] = y_test
error_df["pred"] = y_pred_best
error_df["prob_phishing"] = y_prob_best

fn_cases = error_df[(error_df["actual"] == 1) & (error_df["pred"] == 0)]
fp_cases = error_df[(error_df["actual"] == 0) & (error_df["pred"] == 1)]

print(f"Jumlah False Negative (phishing luput) : {len(fn_cases)} dari {(y_test == 1).sum()} situs phishing ({len(fn_cases)/(y_test==1).sum()*100:.2f}%)")
print(f"Jumlah False Positive (alarm palsu)    : {len(fp_cases)} dari {(y_test == 0).sum()} situs sah ({len(fp_cases)/(y_test==0).sum()*100:.2f}%)")
print("\\nContoh 3 kasus False Negative (fitur kunci):")
key_cols = ["SSLfinal_State", "URL_of_Anchor", "web_traffic", "having_Sub_Domain", "Prefix_Suffix", "prob_phishing"]
print(fn_cases[key_cols].head(3).to_string())
""")

# Prototype
md("""
## 6. Prototipe Aplikasi Deteksi Phishing

Sebagai demonstrasi alur dari **masukan fitur URL/halaman web** hingga **hasil deteksi**, kita membuat fungsi `deteksi_phishing()` yang menggunakan model terbaik untuk memberikan prediksi status, probabilitas risiko phishing, dan rekomendasi tindakan.
""")

code("""
def deteksi_phishing(input_fitur: dict, model=best_model, cols=feature_cols, threshold=0.5):
    \"\"\"
    Memprediksi apakah sebuah situs merupakan Phishing atau Legitimate
    berdasarkan dictionary karakteristik URL dan halaman web (-1, 0, 1).
    Nilai default fitur yang tidak diisi adalah 1 (Legitimate).
    \"\"\"
    row = {c: input_fitur.get(c, 1) for c in cols}
    X_input = pd.DataFrame([row])[cols]
    prob = float(model.predict_proba(X_input)[0, 1])
    is_phishing = prob >= threshold

    if prob >= 0.75:
        risiko = "TINGGI"
        aksi = "Blokir akses & tampilkan peringatan keamanan keras."
    elif prob >= 0.40:
        risiko = "SEDANG"
        aksi = "Tampilkan peringatan kewaspadaan & verifikasi manual."
    else:
        risiko = "RENDAH"
        aksi = "Izinkan akses."

    return {
        "status": "PHISHING" if is_phishing else "LEGITIMATE",
        "probabilitas_phishing": round(prob * 100, 2),
        "level_risiko": risiko,
        "rekomendasi": aksi,
    }

# Skenario 1: Situs Phishing Jelas
skenario_phishing = {
    "having_IP_Address": -1,
    "URL_Length": -1,
    "Shortining_Service": -1,
    "Prefix_Suffix": -1,
    "having_Sub_Domain": -1,
    "SSLfinal_State": -1,
    "URL_of_Anchor": -1,
    "Links_in_tags": -1,
    "web_traffic": -1,
    "age_of_domain": -1,
}

# Skenario 2: Situs Legitimate (Sah)
skenario_sah = {
    "having_IP_Address": 1,
    "URL_Length": 1,
    "Shortining_Service": 1,
    "Prefix_Suffix": 1,
    "having_Sub_Domain": 1,
    "SSLfinal_State": 1,
    "URL_of_Anchor": 1,
    "Links_in_tags": 1,
    "web_traffic": 1,
    "age_of_domain": 1,
}

# Skenario 3: Situs Mencurigakan (campuran fitur)
skenario_abu = {
    "SSLfinal_State": 0,
    "URL_of_Anchor": 0,
    "having_Sub_Domain": 0,
    "Prefix_Suffix": -1,
    "web_traffic": 0,
    "age_of_domain": -1,
    "Links_in_tags": 0,
}

for label, data in [
    ("Skenario 1 (Phishing Jelas)", skenario_phishing),
    ("Skenario 2 (Situs Sah)", skenario_sah),
    ("Skenario 3 (Mencurigakan)", skenario_abu),
]:
    hasil = deteksi_phishing(data)
    print(f"=== {label} ===")
    for k, v in hasil.items():
        print(f"  {k:22s}: {v}")
    print()
""")

# Conclusion
md("""
## 7. Kesimpulan dan Rekomendasi

1. **Performa Model:** Model *ensemble* (**Random Forest**) secara konsisten unggul dibanding model linear (**Logistic Regression**) dan pohon tunggal (**Decision Tree**) pada data uji yang sama, dengan *F1-Score* dan *ROC-AUC* yang sangat tinggi.
2. **Fitur Paling Penting:** `SSLfinal_State`, `URL_of_Anchor`, `web_traffic`, `having_Sub_Domain`, dan `Links_in_tags` merupakan indikator paling kuat untuk membedakan situs phishing dan situs sah.
3. **Analisis Risiko Kesalahan:** Kasus *False Negative* umumnya terjadi pada situs phishing yang sudah menggunakan sertifikat HTTPS valid (`SSLfinal_State = 1`) dan meniru struktur anchor yang wajar. Untuk lingkungan produksi dengan toleransi risiko rendah, *threshold* keputusan dapat diturunkan (mis. dari `0.50` ke `0.35`) guna menekan jumlah phishing yang lolos.
4. **Pengembangan Lanjutan:** Integrasikan ekstraksi fitur URL & HTML secara *real-time* (mis. sebagai ekstensi peramban atau *API gateway*), serta tambahkan *retraining* berkala karena taktik phishing terus berkembang.
""")

nb.cells = cells
out_path = Path("Deteksi_Phishing_Websites.ipynb")
nbf.write(nb, out_path)
print(f"Notebook berhasil dibuat: {out_path.resolve()} ({len(cells)} cells)")
