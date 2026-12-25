# PhishGuard: Deteksi Situs Phishing Berdasarkan Karakteristik URL dan Halaman Web

Proyek tugas kelompok mata kuliah **Keamanan Siber berbasis Sistem Cerdas** (Universitas Darma Persada) untuk mendeteksi situs **phishing** dan **URL berbahaya** secara otomatis menggunakan pendekatan *Machine Learning*.

Repositori ini menyajikan dua eksperimen yang saling melengkapi:
1. **Eksperimen 1 (Fitur Lengkap — URL + SSL + DOM/HTML):** Menggunakan dataset *UCI Phishing Websites* (`11.055` baris, `30` fitur) dengan perbandingan 4 algoritma *supervised learning*.
2. **Eksperimen 2 (Skala Besar — Gabungan + SMOTE):** Menggabungkan dataset *Kaggle Malicious URLs* (`641.119` baris setelah deduplikasi) dan *UCI Phishing Websites* (`11.055` baris) menjadi **`652.174` baris** pada 8 fitur leksikal URL bersama dengan penanganan *imbalanced data* menggunakan **SMOTE**.

---

## 1. Alur Sistem (8 Tahap)

```mermaid
flowchart TD
    A["1. Akuisisi Data\n(Kaggle malicious_phish.csv + UCI Training Dataset.arff)"] --> B["2. Exploratory Data Analysis (EDA)\nDistribusi kelas & identifikasi imbalanced data"]
    B --> C["3. Data Preprocessing & Feature Engineering\nCleaning (dropna & duplikat), label biner (0=Aman, 1=Bahaya), ekstraksi fitur URL"]
    C --> D["4. Data Splitting (80% Train : 20% Test)\nStratified split — data uji tetap murni"]
    D -->|"80% Data Latih"| E["5. Penanganan Imbalance (SMOTE)\nOversampling kelas minoritas hanya di X_train (50:50)"]
    E --> F["6. Training & Perbandingan 4 Model\nLogistic Regression, Decision Tree, Random Forest, Gradient Boosting"]
    D -->|"20% Data Uji Murni"| G["7. Evaluasi Model\nAccuracy, Precision, Recall, F1-Score, ROC-AUC, Confusion Matrix"]
    F --> G
    G --> H["8. Inference / Deployment\nInput URL/HTML baru -> Ekstraksi fitur -> Prediksi Aman / Bahaya"]
```

---

## 2. Struktur Folder

```text
phishguard-url-dom-detector/
├── .gitignore
├── LICENSE
├── README.md
├── Daftar_Group_Tugas_Keamanan_Siber.pdf
├── Presentasi_Deteksi_Phishing.pptx
├── data/
│   ├── README.md
│   └── schema.json                 # Skema fitur & strategi split dataset
├── notebooks/
│   └── Deteksi_Phishing_Websites.ipynb  # EDA, perbandingan model, error analysis, prototipe
├── src/
│   ├── __init__.py
│   ├── features/
│   │   ├── __init__.py
│   │   ├── url_extractor.py        # Ekstraktor fitur URL (lexical, TLD, redirects)
│   │   └── html_extractor.py       # Sanitizer HTML & fitur halaman (forms, iframes, external links)
│   ├── models/
│   │   ├── __init__.py
│   │   ├── train.py                # Pelatihan & evaluasi dataset UCI (30 fitur)
│   │   ├── train_combined.py       # Pipeline gabungan Kaggle + UCI (652K baris + SMOTE)
│   │   └── artifacts/
│   │       ├── metrics.json
│   │       └── combined_metrics.json
│   └── api/
│       ├── __init__.py
│       └── predict.py              # CLI inferensi sederhana dari URL / file HTML
└── tests/
    └── test_features.py            # Unit test parser URL & sanitizer HTML
```

> **Catatan Git:** File dataset mentah berukuran besar (`dataset/*.arff`, `dataset/*.zip`, `*.csv`) serta artefak model biner (`*.joblib`) dikecualikan melalui `.gitignore` agar repositori tetap ringan.

---

## 3. Dataset yang Digunakan

1. **UCI Phishing Websites (`dataset/Training Dataset.arff`)**
   - Sumber: *UCI Machine Learning Repository* (Mohammad, Thabtah, & McCluskey, 2015)
   - Link Download: [archive.ics.uci.edu/dataset/327/phishing websites](https://archive.ics.uci.edu/dataset/327/phishing%20websites)
   - Ukuran: `11.055` baris × `31` kolom (`30` fitur diskret `-1, 0, 1` + `1` target `Result`)
   - Kelas: `6.157` *Legitimate* (`55,7%`) dan `4.898` *Phishing* (`44,3%`)
2. **Kaggle Malicious URLs (`dataset/malicious_phish.csv`)**
   - Sumber: *Kaggle* (`sid321axn/malicious-urls-dataset`)
   - Link Download: [kaggle.com/datasets/sid321axn/malicious-urls-dataset](https://www.kaggle.com/datasets/sid321axn/malicious-urls-dataset?resource=download)
   - Ukuran awal: `651.191` baris (`641.119` baris unik setelah deduplikasi)
   - Distribusi awal: `benign` (`428.103`), `defacement` (`96.457`), `phishing` (`94.111`), `malware` (`32.520`)

---

## 4. Ringkasan Hasil Evaluasi

### A. Eksperimen 1 — Dataset UCI (11.055 baris, 30 fitur URL + SSL + DOM/HTML)

| Model | CV F1 (5-fold) | Accuracy | Precision | Recall | F1-Score | ROC-AUC | FP (Alarm Palsu) | FN (Phishing Luput) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Random Forest** | **0,9659** | **0,9769** | **0,9804** | **0,9673** | **0,9738** | **0,9964** | **19** | **32** |
| Decision Tree | 0,9503 | 0,9697 | 0,9760 | 0,9551 | 0,9654 | 0,9764 | 23 | 44 |
| Gradient Boosting | 0,9474 | 0,9602 | 0,9627 | 0,9469 | 0,9547 | 0,9932 | 36 | 52 |
| Logistic Regression | 0,9180 | 0,9281 | 0,9344 | 0,9010 | 0,9174 | 0,9785 | 62 | 97 |

### B. Eksperimen 2 — Gabungan Kaggle + UCI + SMOTE (652.174 baris, 8 fitur leksikal URL)

- Data latih sebelum SMOTE: `347.389` Aman vs `174.350` Bahaya
- Data latih sesudah SMOTE: `347.389` Aman vs `347.389` Bahaya (`50:50`)
- Data uji murni: `130.435` baris

| Model | Accuracy | Precision | Recall | F1-Score | ROC-AUC | FP (Alarm Palsu) | FN (Bahaya Luput) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **HistGradientBoosting** | **0,7097** | **0,5541** | **0,7423** | **0,6345** | **0,7508** | 27.138 | 10.725 |
| Random Forest | 0,7097 | 0,5540 | 0,7424 | 0,6345 | 0,7508 | 27.152 | 10.719 |
| Decision Tree | 0,7096 | 0,5540 | 0,7424 | 0,6345 | 0,7508 | 27.152 | 10.720 |
| Logistic Regression | 0,7101 | 0,5571 | 0,7189 | 0,6277 | 0,7489 | 26.095 | 11.713 |

### Temuan Utama
- Meskipun jumlah data meningkat **59× lipat** (`11.055` → `652.174`), ketika fitur dibatasi hanya pada 8 fitur biner leksikal URL (tanpa fitur SSL, reputasi trafik, dan DOM/HTML seperti `SSLfinal_State`, `URL_of_Anchor`, dan `web_traffic`), performa keempat model berhenti di sekitar **71% Accuracy / 0,75 AUC**.
- Hal ini membuktikan bahwa **kelengkapan dan kualitas fitur (URL + SSL + DOM/HTML)** jauh lebih berpengaruh terhadap akurasi deteksi phishing dibandingkan sekadar menambah jumlah baris data dengan fitur leksikal minimal.

---

## 5. Cara Menjalankan Proyek

### Prasyarat
Pastikan Python 3.10+ sudah terpasang beserta pustaka berikut:

```bash
pip install numpy pandas scikit-learn imbalanced-learn scipy matplotlib seaborn joblib jupyter nbconvert python-pptx
```

### 1. Menjalankan Unit Test
```bash
python -m unittest discover -s tests -v
```

### 2. Melatih & Mengevaluasi Model UCI (30 Fitur)
```bash
python -m src.models.train
```

### 3. Menjalankan Pipeline Gabungan Kaggle + UCI + SMOTE (8 Tahap)
Pastikan `dataset/malicious_phish.csv` dan `dataset/Training Dataset.arff` tersedia, lalu jalankan:
```bash
python -m src.models.train_combined
```

### 4. Inferensi CLI untuk URL Baru
```bash
python -m src.api.predict --url "http://192.168.0.1/login-bank@evil.xyz"
```

Opsional dengan file HTML halaman web:
```bash
python -m src.api.predict --url "https://example.com" --html-file halaman.html
```

### 5. Membuka Jupyter Notebook
```bash
jupyter notebook notebooks/Deteksi_Phishing_Websites.ipynb
```

---

## 6. Lisensi
Proyek ini menggunakan lisensi yang tercantum pada berkas [LICENSE](LICENSE).
