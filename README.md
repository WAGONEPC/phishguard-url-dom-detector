# PhishGuard: Deteksi Situs Phishing Berdasarkan Karakteristik URL dan Halaman Web

Proyek tugas kelompok mata kuliah **Keamanan Siber berbasis Sistem Cerdas** (Universitas Darma Persada) untuk mendeteksi situs **phishing** dan **URL berbahaya** secara otomatis menggunakan pendekatan *Machine Learning*.

**Kelompok B:**
1. Sayyid Abdullah Azzam
2. Kayla Ariellia Meytha
3. Wahyudin Achmad Fadly
4. Riken Aranda Lubis
5. Ahmad Zidan Aria Hanafi

Repositori ini menyajikan dua eksperimen yang saling melengkapi:
1. **Eksperimen 1 (Fitur Lengkap — URL + SSL + DOM/HTML):** Menggunakan dataset *UCI Phishing Websites* (`11.055` baris, `30` fitur) dengan perbandingan 4 algoritma *supervised learning*.
2. **Eksperimen 2 (Skala Besar — Gabungan + SMOTE):** Menggabungkan dataset *Kaggle Malicious URLs* (`641.119` baris setelah deduplikasi) dan *UCI Phishing Websites* (`11.055` baris) menjadi **`652.174` baris** pada 8 fitur leksikal URL bersama dengan penanganan *imbalanced data* menggunakan **SMOTE**.

---

## 1. Alur Sistem (8 Tahap)

![Alur Sistem Deteksi Phishing & URL Berbahaya (8 Tahap)](assets/alur_sistem_8_tahap.png)

1. **Akuisisi Data:** Mengambil dataset *UCI Phishing Websites* (`.arff`) dan *Kaggle Malicious URLs* (`.csv`).
2. **Pembersihan & Deduplikasi:** Menghapus baris kosong serta duplikat URL pada dataset Kaggle (`651.191` → `641.119` baris unik).
3. **Ekstraksi & Penyelarasan Fitur:** Menggunakan 30 fitur lengkap pada Eksperimen 1, serta menyelaraskan 8 fitur leksikal URL bersama pada Eksperimen 2.
4. **Exploratory Data Analysis (EDA):** Memeriksa distribusi kelas, korelasi, dan *Mutual Information* antar-fitur, sekaligus mengidentifikasi ketimpangan kelas (~`2:1`) pada dataset gabungan.
5. **Stratified Split (80/20):** Membagi data latih dan data uji secara *stratified* (`random_state=42`) agar proporsi kelas tetap konsisten dan data uji murni tidak tersentuh.
6. **Penanganan Imbalance (SMOTE):** Menyeimbangkan data latih pada Eksperimen 2 menjadi `50:50` (**hanya pada `X_train`**) untuk mencegah *data leakage* ke data uji.
7. **Pelatihan & Evaluasi Model:** Melatih 4 algoritma *supervised learning* dan mengevaluasi Accuracy, Precision, Recall, F1-Score, ROC-AUC, serta False Positive (FP) dan False Negative (FN).
8. **Penyimpanan Model & Inferensi:** Menyimpan model terbaik ke `.joblib` untuk dipakai oleh prototipe CLI (`src/api/predict.py`) dan notebook.

---

## 2. Struktur Folder

```text
phishguard-url-dom-detector/
├── .gitignore
├── LICENSE
├── README.md
├── Daftar_Group_Tugas_Keamanan_Siber.pdf
├── Presentasi_Deteksi_Phishing.pptx
├── generate_pptx.py              # Skrip generator slide presentasi (.pptx)
├── data/
│   ├── README.md
│   └── schema.json                 # Skema fitur & strategi split dataset
├── notebooks/
│   ├── Deteksi_Phishing_Websites.ipynb      # Eksperimen 1: EDA, 4 model UCI, prototipe
│   └── Eksperimen_2_Gabungan_SMOTE.ipynb    # Eksperimen 2: Gabungan Kaggle + UCI + SMOTE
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
   - Ukuran: `11.055` baris × `31` kolom (`30` fitur diskret `-1, 0, 1` + `1` target `Result`, `0` *missing values*)
   - Skala Fitur & Target: Nilai fitur `-1` = indikasi phishing, `0` = mencurigakan (*suspicious*), `1` = sah (*legitimate*). Target `Result` dipetakan menjadi `1` (Phishing, semula `-1`) dan `0` (Legitimate, semula `1`).
   - Kelas: `6.157` *Legitimate* (`55,7%`) dan `4.898` *Phishing* (`44,3%`) — relatif seimbang.
2. **Kaggle Malicious URLs (`dataset/malicious_phish.csv`)**
   - Sumber: *Kaggle* (`sid321axn/malicious-urls-dataset`)
   - Link Download: [kaggle.com/datasets/sid321axn/malicious-urls-dataset](https://www.kaggle.com/datasets/sid321axn/malicious-urls-dataset?resource=download)
   - Ukuran awal: `651.191` baris (`641.119` baris unik setelah deduplikasi)
   - Distribusi awal: `benign` (`428.103`), `defacement` (`96.457`), `phishing` (`94.111`), `malware` (`32.520`)
   - Pemetaan Gabungan: `benign` dipetakan menjadi `0` (*Aman*), sedangkan `defacement`, `phishing`, dan `malware` dipetakan menjadi `1` (*Bahaya*). Setelah digabung dengan UCI (`652.174` baris), distribusinya menjadi `434.237` Aman (`66,6%`) vs `217.937` Bahaya (`33,4%`, rasio ~`2:1`).

---

## 4. Ringkasan Hasil Evaluasi

### A. Eksperimen 1 — Dataset UCI (11.055 baris, 30 fitur URL + SSL + DOM/HTML)

| Model | CV F1 (5-fold) | Accuracy | Precision | Recall | F1-Score | ROC-AUC | FP (Alarm Palsu) | FN (Phishing Luput) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Random Forest** | **0,9659** | **0,9769** | **0,9804** | **0,9673** | **0,9738** | **0,9964** | **19** | **32** |
| Decision Tree | 0,9503 | 0,9697 | 0,9760 | 0,9551 | 0,9654 | 0,9764 | 23 | 44 |
| Gradient Boosting | 0,9474 | 0,9602 | 0,9627 | 0,9469 | 0,9547 | 0,9932 | 36 | 52 |
| Logistic Regression | 0,9180 | 0,9281 | 0,9344 | 0,9010 | 0,9174 | 0,9785 | 62 | 97 |

> **Fitur paling berpengaruh (Mutual Information):** `SSLfinal_State` (`0,351`) dan `URL_of_Anchor` (`0,335`), diikuti `Prefix_Suffix`, `web_traffic`, dan `having_Sub_Domain`.

### B. Eksperimen 2 — Gabungan Kaggle + UCI + SMOTE (652.174 baris, 8 fitur leksikal URL)

- **8 fitur leksikal URL bersama:** `url_panjang`, `ada_strip`, `banyak_subdomain`, `ada_at`, `ada_ip`, `shortener`, `double_slash`, dan `ada_https_token`.
- Data latih sebelum SMOTE: `347.389` Aman vs `174.350` Bahaya (`521.739` total)
- Data latih sesudah SMOTE: `347.389` Aman vs `347.389` Bahaya (`694.778` total, `50:50`)
- Data uji murni: `130.435` baris

| Model | Accuracy | Precision | Recall | F1-Score | ROC-AUC | FP (Alarm Palsu) | FN (Bahaya Luput) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **HistGradientBoosting** | **0,7097** | **0,5477** | **0,7539** | **0,6345** | **0,7508** | 27.138 | 10.725 |
| Random Forest | 0,7097 | 0,5476 | 0,7541 | 0,6345 | 0,7508 | 27.152 | 10.719 |
| Decision Tree | 0,7096 | 0,5476 | 0,7541 | 0,6345 | 0,7508 | 27.152 | 10.720 |
| Logistic Regression | 0,7101 | 0,5498 | 0,7313 | 0,6277 | 0,7489 | 26.095 | 11.713 |

### Temuan Utama & Analisis Error
- Meskipun jumlah data meningkat **59× lipat** (`11.055` → `652.174`), ketika fitur dibatasi hanya pada 8 fitur biner leksikal URL (tanpa fitur SSL, reputasi trafik, dan DOM/HTML seperti `SSLfinal_State`, `URL_of_Anchor`, dan `web_traffic`), performa keempat model berhenti di sekitar **71% Accuracy / 0,75 AUC**.
- Hal ini membuktikan bahwa **kelengkapan dan kualitas fitur (URL + SSL + DOM/HTML)** jauh lebih berpengaruh terhadap akurasi deteksi phishing dibandingkan sekadar menambah jumlah baris data dengan fitur leksikal minimal.
- **Perspektif Keamanan (FP vs FN):** Pada konteks deteksi phishing, **False Negative (FN)** lebih berisiko karena situs berbahaya lolos dan pengguna berpotensi kehilangan kredensial atau dana, sedangkan **False Positive (FP)** menurunkan kenyamanan (*usability*) akibat pemblokiran situs sah. Pada Eksperimen 1 (`2.211` data uji), **Random Forest** unggul karena menekan keduanya sekaligus paling rendah (`19` FP dan `32` FN).

### Ekstraksi Fitur & Prototipe Inferensi (`src/features/` & `src/api/predict.py`)
- **Ekstraktor URL (`url_extractor.py`):** Mengekstrak `11` fitur statis dari string URL ke skala UCI (`-1, 0, 1`), meliputi alamat IP pada host, panjang URL, layanan *shortener*, simbol `@`, *double-slash redirect*, tanda `-` pada domain, jumlah subdomain & TLD mencurigakan, port non-standar, token `https`, status skema `https`, serta parameter redirect.
- **Ekstraktor & Sanitizer HTML (`html_extractor.py`):** Membersihkan tag `<script>`, `<style>`, komentar HTML, dan *event handler* inline (`on*=`), lalu mengekstrak `5` fitur DOM (`URL_of_Anchor`, `SFH`, `Submitting_to_email`, `Iframe`, `Request_URL`).
- **Inferensi CLI (`predict.py`):** Menggabungkan fitur URL (dan HTML jika `--html-file` diberikan), mengisi fitur eksternal yang belum diekstrak langsung (misalnya `web_traffic`, `Page_Rank`, `Google_Index`) dengan nilai default netral `1`, lalu mengeluarkan status (`PHISHING`/`LEGITIMATE`), probabilitas (%), dan level risiko (`TINGGI` ≥ 75%, `SEDANG` 40%–74%, `RENDAH` < 40%).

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
jupyter notebook notebooks/Eksperimen_2_Gabungan_SMOTE.ipynb
```

### 6. Membuat Ulang Slide Presentasi (`.pptx`)
```bash
python generate_pptx.py
```

---

## 6. Lisensi
Proyek ini menggunakan lisensi yang tercantum pada berkas [LICENSE](LICENSE).
